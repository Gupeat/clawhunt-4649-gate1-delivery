"""EMBER Gate1 procedural assets: shared primitives, materials, mesh builder.
Pure-Blender, no external assets, no absolute paths."""
import bpy, bmesh, math
from mathutils import Vector, Matrix, Quaternion, Euler

TAU = math.tau

def srgb(hexstr):
    h = hexstr.lstrip('#')
    vals = [int(h[i:i+2], 16) / 255.0 for i in (0, 2, 4)]
    lin = [(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4) for c in vals]
    return (lin[0], lin[1], lin[2], 1.0)

def _set(node, names, value):
    for n in names:
        if n in node.inputs:
            try:
                node.inputs[n].default_value = value
                return True
            except Exception:
                pass
    return False

_MATS = {}

def reset_materials():
    _MATS.clear()

def get_mat(name, color, rough=0.65, metal=0.0, spec=0.35, emit=None, emit_strength=0.0,
            alpha=1.0, blended=False, sheen=0.0, coat=0.0):
    if name in _MATS:
        return _MATS[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = None
    for n in nt.nodes:
        if n.type == 'BSDF_PRINCIPLED':
            bsdf = n
    if bsdf is None:
        bsdf = nt.nodes.new('ShaderNodeBsdfPrincipled')
        out = nt.nodes.new('ShaderNodeOutputMaterial')
        nt.links.new(bsdf.outputs[0], out.inputs[0])
    _set(bsdf, ['Base Color'], color)
    _set(bsdf, ['Roughness'], rough)
    _set(bsdf, ['Metallic'], metal)
    _set(bsdf, ['Specular IOR Level', 'Specular'], spec)
    _set(bsdf, ['Sheen Weight', 'Sheen'], sheen)
    _set(bsdf, ['Coat Weight', 'Clearcoat'], coat)
    _set(bsdf, ['Coat Roughness', 'Clearcoat Roughness'], 0.15)
    if emit is not None:
        _set(bsdf, ['Emission Color', 'Emission'], emit)
        _set(bsdf, ['Emission Strength'], emit_strength)
    if alpha < 1.0:
        _set(bsdf, ['Alpha'], alpha)
        if blended:
            try:
                m.surface_render_method = 'BLENDED'
            except Exception:
                pass
            try:
                m.use_transparency_overlap = False
            except Exception:
                pass
    m.diffuse_color = color
    _MATS[name] = m
    return m

def rock_mat(name, c_dark, c_mid, c_light, scale=1.6, detail=4.0, rough=0.88, bump=0.25):
    if name in _MATS:
        return _MATS[name]
    m = get_mat(name, c_mid, rough=rough, spec=0.25)
    nt = m.node_tree
    bsdf = [n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'][0]
    tc = nt.nodes.new('ShaderNodeTexCoord')
    noise = nt.nodes.new('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value = scale
    noise.inputs['Detail'].default_value = detail
    try: noise.inputs['Roughness'].default_value = 0.62
    except Exception: pass
    nt.links.new(tc.outputs['Object'], noise.inputs['Vector'])
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    e = ramp.color_ramp.elements
    e[0].position = 0.30; e[0].color = c_dark
    e[1].position = 0.72; e[1].color = c_light
    mid = ramp.color_ramp.elements.new(0.52); mid.color = c_mid
    nt.links.new(noise.outputs['Fac'], ramp.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'], bsdf.inputs['Base Color'])
    noise2 = nt.nodes.new('ShaderNodeTexNoise')
    noise2.inputs['Scale'].default_value = scale * 5.0
    noise2.inputs['Detail'].default_value = 3.0
    nt.links.new(tc.outputs['Object'], noise2.inputs['Vector'])
    bmp = nt.nodes.new('ShaderNodeBump')
    bmp.inputs['Strength'].default_value = bump
    bmp.inputs['Distance'].default_value = 0.05
    nt.links.new(noise2.outputs['Fac'], bmp.inputs['Height'])
    nt.links.new(bmp.outputs['Normal'], bsdf.inputs['Normal'])
    _MATS[name] = m
    return m

def noise_tex_mat(name, base_colors, scale=5.0, detail=3.0, rough=0.7, sheen=0.2, bump=0.15, emit_strength=0.0):
    """Procedural colour-variation cloth/rock material with object-space noise."""
    if name in _MATS:
        return _MATS[name]
    c0, c1 = base_colors
    m = get_mat(name, c1, rough=rough, spec=0.3, sheen=sheen)
    nt = m.node_tree
    bsdf = [n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'][0]
    tc = nt.nodes.new('ShaderNodeTexCoord')
    noise = nt.nodes.new('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value = scale
    noise.inputs['Detail'].default_value = detail
    nt.links.new(tc.outputs['Object'], noise.inputs['Vector'])
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    e = ramp.color_ramp.elements
    e[0].position = 0.32; e[0].color = c0
    e[1].position = 0.68; e[1].color = c1
    nt.links.new(noise.outputs['Fac'], ramp.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'], bsdf.inputs['Base Color'])
    if emit_strength > 0:
        _set(bsdf, ['Emission Color', 'Emission'], c1)
        _set(bsdf, ['Emission Strength'], emit_strength)
        nt.links.new(ramp.outputs['Color'], bsdf.inputs.get('Emission Color', bsdf.inputs.get('Emission')))
    bmp = nt.nodes.new('ShaderNodeBump')
    bmp.inputs['Strength'].default_value = bump
    bmp.inputs['Distance'].default_value = 0.02
    nt.links.new(noise.outputs['Fac'], bmp.inputs['Height'])
    nt.links.new(bmp.outputs['Normal'], bsdf.inputs['Normal'])
    _MATS[name] = m
    return m

# ---------------------------------------------------------------------------
# Geometry generators (return verts, faces in world/armature space)
# ---------------------------------------------------------------------------

def axes_matrix(ax, ay, az):
    """3x3 matrix with columns ax, ay, az."""
    return Matrix(((ax[0], ay[0], az[0]), (ax[1], ay[1], az[1]), (ax[2], ay[2], az[2])))

def ellipsoid(c, r, segs=14, rings=9, R=None):
    c = Vector(c)
    verts = []
    if R is None:
        R = Matrix.Identity(3)
    # poles + rings
    verts.append(c + R @ Vector((0, 0, r[2])))
    for i in range(1, rings):
        lat = math.pi * i / rings
        z = math.cos(lat)
        rad = math.sin(lat)
        for j in range(segs):
            lon = TAU * j / segs
            p = Vector((r[0] * rad * math.cos(lon), r[1] * rad * math.sin(lon), r[2] * z))
            verts.append(c + R @ p)
    verts.append(c + R @ Vector((0, 0, -r[2])))
    faces = []
    for j in range(segs):
        faces.append((0, 1 + j, 1 + (j + 1) % segs))
    for i in range(rings - 2):
        a = 1 + i * segs
        b = a + segs
        for j in range(segs):
            j2 = (j + 1) % segs
            faces.append((a + j, b + j, b + j2, a + j2))
    last = len(verts) - 1
    a = 1 + (rings - 2) * segs
    for j in range(segs):
        faces.append((last, a + (j + 1) % segs, a + j))
    return verts, faces

def loft(rings, close_ends=True, cyclic=False, segs=None):
    """rings: list of lists of Vector (equal length). Returns verts/faces."""
    n = len(rings[0])
    verts = [tuple(p) for ring in rings for p in ring]
    faces = []
    m = len(rings)
    rng = range(m if cyclic else m - 1)
    for i in rng:
        i2 = (i + 1) % m
        for j in range(n):
            j2 = (j + 1) % n
            faces.append((i * n + j, i * n + j2, i2 * n + j2, i2 * n + j))
    if close_ends and not cyclic:
        c0 = sum((Vector(p) for p in rings[0]), Vector()) / n
        c1 = sum((Vector(p) for p in rings[-1]), Vector()) / n
        verts.append(tuple(c0)); verts.append(tuple(c1))
        a0 = len(verts) - 2; a1 = len(verts) - 1
        for j in range(n):
            j2 = (j + 1) % n
            faces.append((a0, j2, j))
            b = (m - 1) * n
            faces.append((a1, b + j, b + j2))
    return verts, faces

def ellipse_ring(z, a, b, cx=0.0, cy=0.0, segs=18, phase=0.0):
    return [Vector((cx + a * math.cos(TAU * j / segs + phase), cy + b * math.sin(TAU * j / segs + phase), z)) for j in range(segs)]

def frames_along(points):
    """Parallel-transport-ish frames along a polyline. Returns list of (tangent, u, v)."""
    pts = [Vector(p) for p in points]
    n = len(pts)
    tans = []
    for i in range(n):
        if i == 0: t = pts[1] - pts[0]
        elif i == n - 1: t = pts[-1] - pts[-2]
        else: t = pts[i + 1] - pts[i - 1]
        tans.append(t.normalized())
    ref = Vector((0, 0, 1))
    if abs(tans[0].dot(ref)) > 0.9:
        ref = Vector((0, 1, 0))
    u = tans[0].cross(ref).normalized()
    v = tans[0].cross(u).normalized()
    res = []
    for i in range(n):
        t = tans[i]
        u = (u - t * u.dot(t))
        if u.length < 1e-6:
            u = t.cross(Vector((1, 0, 0)))
        u.normalize()
        v = t.cross(u).normalized()
        res.append((t, u.copy(), v))
    return res

def tube(points, radii, sides=8, round_ends=True, ry_scale=1.0):
    pts = [Vector(p) for p in points]
    frames = frames_along(pts)
    rings = []
    for p, (t, u, v), r in zip(pts, frames, radii):
        ring = [p + u * (r * math.cos(TAU * j / sides)) + v * (r * ry_scale * math.sin(TAU * j / sides)) for j in range(sides)]
        rings.append(ring)
    verts = [tuple(q) for ring in rings for q in ring]
    faces = []
    n = sides
    for i in range(len(rings) - 1):
        for j in range(n):
            j2 = (j + 1) % n
            faces.append((i * n + j, i * n + j2, (i + 1) * n + j2, (i + 1) * n + j))
    c0 = len(verts); verts.append(tuple(pts[0] - frames[0][0] * (radii[0] * 0.6 if round_ends else 0.0)))
    c1 = len(verts); verts.append(tuple(pts[-1] + frames[-1][0] * (radii[-1] * 0.6 if round_ends else 0.0)))
    for j in range(n):
        j2 = (j + 1) % n
        faces.append((c0, j2, j))
        b = (len(rings) - 1) * n
        faces.append((c1, b + j, b + j2))
    return verts, faces

def rounded_tube(p1, p2, r1, r2, sides=10, n=4):
    """Tapered rounded limb segment along p1->p2."""
    p1 = Vector(p1); p2 = Vector(p2)
    pts = []; rad = []
    for i in range(n + 1):
        t = i / n
        pts.append(p1.lerp(p2, t))
        rad.append(r1 + (r2 - r1) * t)
    return tube(pts, rad, sides=sides, round_ends=True)

def torus(center, R, r, axis=(0, 0, 1), segs=28, sides=8, R2=None, arc=TAU, start=0.0):
    c = Vector(center); az = Vector(axis).normalized()
    ref = Vector((0, 0, 1)) if abs(az.z) < 0.9 else Vector((0, 1, 0))
    ux = ref.cross(az).normalized(); uy = az.cross(ux).normalized()
    if R2 is None: R2 = R
    verts = []
    closed = abs(arc - TAU) < 1e-6
    nseg = segs if closed else segs + 1
    for i in range(nseg):
        th = start + arc * i / segs
        radial = ux * math.cos(th) + uy * math.sin(th)
        ctr = c + ux * (R * math.cos(th)) + uy * (R2 * math.sin(th))
        for j in range(sides):
            ph = TAU * j / sides
            verts.append(tuple(ctr + radial * (r * math.cos(ph)) + az * (r * math.sin(ph))))
    faces = []
    for i in range(segs if closed else segs):
        i2 = (i + 1) % nseg if closed else i + 1
        if not closed and i + 1 >= nseg: break
        for j in range(sides):
            j2 = (j + 1) % sides
            faces.append((i * sides + j, i2 * sides + j, i2 * sides + j2, i * sides + j2))
    if not closed:
        try:
            faces.append(tuple(range(sides - 1, -1, -1)))
            b = (nseg - 1) * sides
            faces.append(tuple(b + j for j in range(sides)))
        except Exception:
            pass
    return verts, faces

def box(center, size, R=None):
    c = Vector(center)
    sx, sy, sz = size[0] / 2, size[1] / 2, size[2] / 2
    if R is None: R = Matrix.Identity(3)
    signs = [(-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1), (-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)]
    verts = [tuple(c + R @ Vector((x * sx, y * sy, z * sz))) for x, y, z in signs]
    faces = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    return verts, faces

def rot_z(a): return Matrix.Rotation(a, 3, 'Z')
def rot_x(a): return Matrix.Rotation(a, 3, 'X')
def rot_y(a): return Matrix.Rotation(a, 3, 'Y')
def euler_deg(x=0.0, y=0.0, z=0.0):
    return (Matrix.Rotation(math.radians(z), 3, 'Z') @ Matrix.Rotation(math.radians(y), 3, 'Y') @ Matrix.Rotation(math.radians(x), 3, 'X'))

def smoothstep(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)

def lerp(a, b, t):
    return a + (b - a) * t

def hash01(i, seed=0.0):
    x = math.sin(i * 127.1 + seed * 311.7) * 43758.5453
    return x - math.floor(x)

# ---------------------------------------------------------------------------
# Mesh builder
# ---------------------------------------------------------------------------

class Builder:
    def __init__(self, name="mesh"):
        self.name = name
        self.v = []
        self.vw = []
        self.faces = []
        self.fmat = []
        self.fsmooth = []

    def add(self, verts, faces, mat, weights, smooth=True, fmats=None):
        base = len(self.v)
        for p in verts:
            v = Vector(p)
            self.v.append(tuple(v))
            if callable(weights):
                self.vw.append(dict(weights(v)))
            else:
                self.vw.append(dict(weights))
        for i, f in enumerate(faces):
            self.faces.append(tuple(base + j for j in f))
            self.fmat.append(fmats[i] if fmats else mat)
            self.fsmooth.append(smooth)

    def add_multi(self, verts, faces, fmats, weights, smooth=True):
        self.add(verts, faces, fmats[0], weights, smooth=smooth, fmats=fmats)

    def finish(self, coll, arm_obj=None, materials=None, origin=(0, 0, 0)):
        ox, oy, oz = origin
        mesh = bpy.data.meshes.new(self.name + "_mesh")
        mesh.from_pydata([(x - ox, y - oy, z - oz) for x, y, z in self.v], [], self.faces)
        mesh.update()
        mats = []
        for mn in self.fmat:
            if mn not in mats: mats.append(mn)
        for mn in mats:
            m = get_mat(mn, (0.5, 0.5, 0.5, 1)) if materials is None else materials.get(mn) or get_mat(mn, (0.5, 0.5, 0.5, 1))
            mesh.materials.append(m)
        idx = {mn: i for i, mn in enumerate(mats)}
        for i, p in enumerate(mesh.polygons):
            p.material_index = idx[self.fmat[i]]
            p.use_smooth = self.fsmooth[i]
        mesh.validate(verbose=False)
        mesh.update()
        obj = bpy.data.objects.new(self.name, mesh)
        obj.location = origin
        coll.objects.link(obj)
        if arm_obj is not None:
            groups = {}
            for vi, w in enumerate(self.vw):
                for bn, val in w.items():
                    if val <= 0: continue
                    if bn not in groups:
                        groups[bn] = obj.vertex_groups.new(name=bn)
                    groups[bn].add([vi], float(val), 'REPLACE')
            mod = obj.modifiers.new(name="Armature", type='ARMATURE')
            mod.object = arm_obj
            obj.parent = arm_obj
        return obj

def link_collection(name, parent=None):
    c = bpy.data.collections.get(name)
    if c is None:
        c = bpy.data.collections.new(name)
        (parent or bpy.context.scene.collection).children.link(c)
    return c
