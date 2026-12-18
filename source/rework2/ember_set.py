"""EMBER Gate1 set, props and procedural materials. Pure-Blender, armature-space coords."""
import bpy, math, random
from mathutils import Vector, Matrix, Quaternion
from ember_lib import *

S_B = 0.915
WALL_Y = 2.20
# ---------------------------------------------------------------------------
# Materials
# ---------------------------------------------------------------------------
def build_materials():
    reset_materials()
    def gm(name, hexc, **kw): return get_mat(name, srgb(hexc), **kw)
    # characters
    gm('MAT_A_Skin', '#C89474', rough=0.52, spec=0.32)
    gm('MAT_A_SkinShade', '#A26F58', rough=0.6)
    gm('MAT_A_Lip', '#7A4537', rough=0.5)
    gm('MAT_B_Skin', '#754936', rough=0.5, spec=0.34)
    gm('MAT_B_SkinShade', '#563427', rough=0.58)
    gm('MAT_B_Lip', '#8A433A', rough=0.45)
    gm('MAT_EyeWhite', '#E3D8C6', rough=0.22, spec=0.5)
    gm('MAT_IrisA', '#73856E', rough=0.2, spec=0.5)
    gm('MAT_IrisB', '#3A2419', rough=0.2, spec=0.5)
    gm('MAT_Pupil', '#0B0908', rough=0.15, spec=0.6)
    gm('MAT_EyeGlint', '#FFF3D6', rough=0.2, emit=srgb('#FFF3D6'), emit_strength=1.6)
    gm('MAT_A_Hair', '#C4BFB2', rough=0.6, spec=0.3)
    gm('MAT_A_HairShade', '#A29D91', rough=0.65)
    gm('MAT_A_Brow', '#777065', rough=0.7)
    gm('MAT_A_Beard', '#B6B1A4', rough=0.7)
    gm('MAT_B_Hair', '#18161B', rough=0.36, spec=0.5)
    gm('MAT_B_HairHi', '#26222B', rough=0.35, spec=0.5)
    gm('MAT_B_Brow', '#191311', rough=0.6)
    gm('MAT_MouthDark', '#2B1512', rough=0.65)
    noise_tex_mat('MAT_A_Rust', (srgb('#7A4029'), srgb('#93523A')), scale=22, rough=0.82, sheen=0.35, bump=0.12)
    gm('MAT_A_RustDark', '#6C3A29', rough=0.8)
    noise_tex_mat('MAT_A_Scarf', (srgb('#9A6630'), srgb('#BC853F')), scale=30, rough=0.85, sheen=0.4, bump=0.12)
    gm('MAT_A_Shirt', '#3B322D', rough=0.8)
    gm('MAT_A_Bracer', '#5A3A28', rough=0.48, spec=0.42)
    gm('MAT_A_BracerTrim', '#3E271B', rough=0.5)
    gm('MAT_A_Belt', '#32241B', rough=0.5)
    gm('MAT_A_Buckle', '#9A7A4A', rough=0.4, metal=0.7)
    noise_tex_mat('MAT_A_Pants', (srgb('#424C59'), srgb('#505B6B')), scale=18, rough=0.84, sheen=0.25, bump=0.12)
    gm('MAT_A_Boots', '#4B3324', rough=0.52, spec=0.4)
    gm('MAT_Sole', '#1D1714', rough=0.7)
    noise_tex_mat('MAT_B_Teal', (srgb('#194C54'), srgb('#23636D')), scale=20, rough=0.8, sheen=0.32, bump=0.12)
    gm('MAT_B_Indigo', '#244B6A', rough=0.8)
    gm('MAT_B_HairTie', '#2F8F8A', rough=0.6, sheen=0.2)
    gm('MAT_B_Vest', '#6B4A34', rough=0.52, spec=0.38)
    gm('MAT_B_VestTrim', '#4C3425', rough=0.55)
    gm('MAT_B_Pocket', '#77543C', rough=0.56)
    gm('MAT_Brass', '#B08A45', rough=0.34, metal=0.72)
    noise_tex_mat('MAT_B_Pants', (srgb('#272B31'), srgb('#343941')), scale=18, rough=0.84, sheen=0.25, bump=0.12)
    gm('MAT_B_Boots', '#402C20', rough=0.5, spec=0.4)
    # environment / mural
    rock_mat('MAT_Rock_Wall', srgb('#12181D'), srgb('#1E252B'), srgb('#31363A'), scale=1.1, detail=5, rough=0.84, bump=0.35)
    rock_mat('MAT_Rock_Floor', srgb('#14171A'), srgb('#22262A'), srgb('#34363A'), scale=1.6, rough=0.8, bump=0.25)
    rock_mat('MAT_Rock_Plinth', srgb('#3A322D'), srgb('#584B41'), srgb('#77685A'), scale=7.0, detail=5, rough=0.86, bump=0.3)
    rock_mat('MAT_Rock_Fg', srgb('#0A0F13'), srgb('#141A1F'), srgb('#232A2F'), scale=2.4, rough=0.82, bump=0.4)
    gm('MAT_Puddle', '#12202C', rough=0.06, spec=0.6, coat=0.6)
    gm('MAT_Mural_Red', '#B5522E', rough=0.92, spec=0.12)
    gm('MAT_Mural_Yellow', '#CC9643', rough=0.92, spec=0.12)
    gm('MAT_Mural_Pale', '#DCC8A6', rough=0.92, spec=0.12)
    gm('MAT_Mural_Charcoal', '#2C2422', rough=0.92, spec=0.12)
    gm('MAT_Mural_DeepRed', '#8F3D25', rough=0.92, spec=0.12)
    gm('MAT_Mural_Burgundy', '#632E25', rough=0.92, spec=0.12)
    gm('MAT_Mural_Cream', '#E6D3AE', rough=0.9, spec=0.12)
    gm('MAT_Fissure_Glow', '#BFE0F2', rough=0.5, emit=srgb('#BFE0F2'), emit_strength=0.15)
    # props
    noise_tex_mat('MAT_Jar_Clay', (srgb('#B45530'), srgb('#D27C4A')), scale=26, detail=4, rough=0.7, sheen=0.05, bump=0.1)
    gm('MAT_Jar_Spiral', '#E7B36A', rough=0.4, spec=0.4, metal=0.12, emit=srgb('#F2C078'), emit_strength=0.08)
    gm('MAT_Jar_Groove', '#8C4A2B', rough=0.7)
    gm('MAT_Jar_Stamp', '#6B3A25', rough=0.72)
    gm('MAT_Jar_Notch', '#6F3D28', rough=0.72)
    gm('MAT_Jar_Inner', '#3E2418', rough=0.85)
    noise_tex_mat('MAT_Torch_Wood', (srgb('#3F2B1B'), srgb('#634428')), scale=24, rough=0.62, sheen=0.05, bump=0.25)
    gm('MAT_Torch_Pommel', '#3A281B', rough=0.78)
    gm('MAT_Torch_Cord', '#4A3121', rough=0.72)
    gm('MAT_Torch_Head', '#241C18', rough=0.3, spec=0.5, sheen=0.15)
    gm('MAT_Torch_HeadBand', '#3D2C22', rough=0.48, spec=0.4)
    noise_tex_mat('MAT_Brush_Wood', (srgb('#7E5B3C'), srgb('#A47B52')), scale=28, rough=0.5, bump=0.1)
    gm('MAT_Brush_Ferrule', '#8C8572', rough=0.38, metal=0.65)
    gm('MAT_Brush_Bristle', '#D6C39C', rough=0.8, sheen=0.3)
    gm('MAT_Brush_BristleTip', '#B09F7E', rough=0.8)
    gm('MAT_Ember', '#FF5A1F', rough=0.5, emit=srgb('#FF5A1F'), emit_strength=0.0)
    gm('MAT_Ember_Hot', '#FFC46B', rough=0.5, emit=srgb('#FFC46B'), emit_strength=0.0)
    # FX
    for nm, hx, st in [('MAT_Flame_Core', '#FFE7A8', 24.0), ('MAT_Flame_Mid', '#FFB25C', 12.0), ('MAT_Flame_Outer', '#FF7A2A', 5.0)]:
        gm(nm, hx, rough=0.5, emit=srgb(hx), emit_strength=st)
    gm('MAT_Torch_Smoke', '#46515C', rough=0.95, spec=0.0, emit=srgb('#5C6C80'), emit_strength=0.015, alpha=0.0, blended=True)
    gm('MAT_Dust', '#FFE4B0', rough=0.4, emit=srgb('#FFE0A8'), emit_strength=1.0, alpha=0.75, blended=True)
    gm('MAT_Shaft', '#BFE0F2', rough=0.5, emit=srgb('#BFE0F2'), emit_strength=0.0, alpha=0.075, blended=True)
    gm('MAT_Shaft_Warm', '#FFE4B0', rough=0.5, emit=srgb('#FFE4B0'), emit_strength=0.0, alpha=0.05, blended=True)
    gm('MAT_Ripple', '#8FB4D9', rough=0.2, emit=srgb('#8FB4D9'), emit_strength=0.5, alpha=0.3, blended=True)
    return True

# ---------------------------------------------------------------------------
# Jar profile / helpers
# ---------------------------------------------------------------------------
JAR_H = 0.340
_JAR_PROFILE = [(0.000, 0.0500), (0.006, 0.0530), (0.030, 0.0570), (0.055, 0.0660), (0.085, 0.0920),
                (0.115, 0.1180), (0.140, 0.1310), (0.165, 0.1350), (0.190, 0.1325), (0.215, 0.1235),
                (0.238, 0.1080), (0.254, 0.0880), (0.268, 0.0690), (0.280, 0.0585), (0.298, 0.0565),
                (0.314, 0.0575), (0.324, 0.0650), (0.332, 0.0695), (0.340, 0.0688)]

def jar_radius(z):
    z = max(0.0, min(JAR_H, z))
    for i in range(len(_JAR_PROFILE) - 1):
        z0, r0 = _JAR_PROFILE[i]; z1, r1 = _JAR_PROFILE[i + 1]
        if z <= z1:
            t = (z - z0) / max(1e-9, z1 - z0)
            return r0 + (r1 - r0) * t
    return _JAR_PROFILE[-1][1]

def jar_point(theta_deg, z, off=0.0):
    th = math.radians(theta_deg)
    r = jar_radius(z) + off
    return Vector((r * math.cos(th), r * math.sin(th), z))

def jar_normal_out(theta_deg, z):
    th = math.radians(theta_deg)
    e = 0.004
    slope = (jar_radius(z + e) - jar_radius(z - e)) / (2 * e)
    n = Vector((math.cos(th), math.sin(th), -slope))
    return n.normalized()

# ---------------------------------------------------------------------------
# Plinth
# ---------------------------------------------------------------------------
def rounded_rect_ring(z, a, b, cx=0.0, cy=0.0, segs=28, expo=6.0):
    pts = []
    for j in range(segs):
        t = TAU * j / segs
        c, s = math.cos(t), math.sin(t)
        x = a * (abs(c) ** (2.0 / expo)) * (1 if c >= 0 else -1)
        y = b * (abs(s) ** (2.0 / expo)) * (1 if s >= 0 else -1)
        pts.append(Vector((cx + x, cy + y, z)))
    return pts

def build_plinth(coll):
    # rework2: one waist-high weathered offering stone between two standing figures.
    # Top is exactly z=1.020; no seat, no stepped riser, no carved foreground motifs.
    rings = []
    for z, a, b in [(-0.012, 0.345, 0.270), (0.018, 0.345, 0.270), (0.032, 0.325, 0.254),
                    (0.072, 0.300, 0.233), (0.110, 0.266, 0.207), (0.155, 0.246, 0.191),
                    (0.200, 0.238, 0.184), (0.260, 0.231, 0.178), (0.50, 0.220, 0.169),
                    (0.72, 0.223, 0.171), (0.86, 0.236, 0.181), (0.955, 0.253, 0.195),
                    (0.990, 0.270, 0.207), (1.010, 0.274, 0.210), (1.020, 0.262, 0.200)]:
        rings.append(rounded_rect_ring(z, a, b, 0.0, -0.105, segs=36, expo=5.2))
    v, f = loft(rings, close_ends=True)
    B = Builder('ENV_Plinth')
    B.add(v, f, 'MAT_Rock_Plinth', {})
    return B.finish(coll)

# ---------------------------------------------------------------------------
# Jar
# ---------------------------------------------------------------------------
def build_jar(coll):
    segs = 40
    outer = []
    for z, r in _JAR_PROFILE:
        outer.append(ellipse_ring(z, r, r, segs=segs))
    # inner rim and cavity
    inner_def = [(0.340, 0.0615), (0.336, 0.0585), (0.326, 0.0550), (0.304, 0.0510), (0.276, 0.0480),
                 (0.240, 0.0440), (0.200, 0.0360), (0.165, 0.0280)]
    rings = outer + [ellipse_ring(z, r, r, segs=segs) for z, r in inner_def]
    v, f = loft(rings, close_ends=True)
    # fmats: outer rings use clay; rim top band / inner use darker
    fm = []
    n_outer_seg = len(_JAR_PROFILE) - 1
    total_bands = len(rings) - 1
    for band in range(total_bands):
        fm += [('MAT_Jar_Clay' if band < n_outer_seg - 1 else 'MAT_Jar_Groove')] * segs
    # caps
    fm += ['MAT_Jar_Clay'] + ['MAT_Jar_Inner'] * (segs + 1)
    # adjust count exactly: loft adds segs tris + segs tris for two caps
    fm = []
    for band in range(total_bands):
        fm += [('MAT_Jar_Clay' if band < n_outer_seg - 1 else 'MAT_Jar_Groove')] * segs
    fm += ['MAT_Jar_Clay'] * (segs + 1) + ['MAT_Jar_Inner'] * (segs)
    # Actually loft appends faces: band quads, then cap0 segs, then cap1 segs
    fm = []
    for band in range(total_bands):
        fm += [('MAT_Jar_Clay' if band < n_outer_seg - 1 else 'MAT_Jar_Groove')] * segs
    fm += ['MAT_Jar_Clay'] * segs + ['MAT_Jar_Inner'] * segs
    if len(fm) != len(f):
        fm = ['MAT_Jar_Clay'] * len(f)
    B = Builder('PROP_Jar')
    B.add(v, f, 'MAT_Jar_Clay', {}, fmats=fm)
    # spiral motif on front, raised tube following the jar surface
    turns = 2.35
    pts = []; radii = []
    N = 110
    for i in range(N + 1):
        t = i / N
        ang = TAU * turns * t
        sr = 0.061 * t
        du = sr * math.cos(ang)
        dz = sr * math.sin(ang)
        zc = dz + 0.212
        th0 = -math.pi / 2
        rr = jar_radius(zc)
        th = th0 + du / rr
        r = rr + 0.0030
        pts.append(Vector((r * math.cos(th), r * math.sin(th), zc)))
        radii.append(0.0010 + 0.0028 * smoothstep(min(1.0, t * 5.0)))
    v2, f2 = tube(pts, radii, sides=6, round_ends=True)
    B.add(v2, f2, 'MAT_Jar_Spiral', {})
    # spiral centre boss
    p0 = jar_point(-90, 0.212, 0.0045)
    v3, f3 = ellipsoid(p0, (0.009, 0.006, 0.009), segs=10, rings=6)
    B.add(v3, f3, 'MAT_Jar_Spiral', {})
    # shoulder incised rings (two raised/inset dark bands)
    for z, rr in [(0.247, 0.0030), (0.262, 0.0030)]:
        pth = []
        for j in range(64):
            th = TAU * j / 64
            r = jar_radius(z) + 0.0006
            pth.append(Vector((r * math.cos(th), r * math.sin(th), z + 0.003 * math.sin(th * 6))))
        v4, f4 = tube(pth, [rr] * len(pth), sides=5, round_ends=False)
        # close loop manually: approximate with torus-like; acceptable open seam tiny
        B.add(v4, f4, 'MAT_Jar_Groove', {})
    # stamped handprint/crescent marks around shoulder
    for th_deg, z, mat in [(-52, 0.287, 'MAT_Jar_Stamp'), (-18, 0.296, 'MAT_Jar_Stamp'), (22, 0.287, 'MAT_Jar_Stamp'),
                           (118, 0.29, 'MAT_Jar_Stamp'), (175, 0.287, 'MAT_Jar_Stamp'), (-120, 0.292, 'MAT_Jar_Stamp')]:
        for k in range(4):
            off = (k - 1.5) * 5.0
            p = jar_point(th_deg + off, z + (0.012 if k % 2 else 0.0), 0.0012)
            vv, ff = ellipsoid(p, (0.0075, 0.004, 0.010), segs=8, rings=5)
            B.add(vv, ff, mat, {})
    # small notch / chip at lip right-back local theta +45deg
    notch_pos = Vector((jar_radius(0.333) * math.cos(math.radians(45)), jar_radius(0.333) * math.sin(math.radians(45)), 0.333))
    v5, f5 = ellipsoid(notch_pos, (0.014, 0.012, 0.009), segs=10, rings=6, R=rot_z(math.radians(45)))
    B.add(v5, f5, 'MAT_Jar_Notch', {})
    obj = B.finish(coll, origin=(0, 0, 0))
    obj.location = (0.0, -0.12, 0.72)
    return obj

# ---------------------------------------------------------------------------
# Torch
# ---------------------------------------------------------------------------
TORCH_LEN = 0.505
TORCH_HEAD_S = 0.435
TORCH_HEAD_ANCHOR_Z = 0.492
_TORCH_R = [(0.000, 0.0190), (0.003, 0.0215), (0.055, 0.0218), (0.060, 0.0205), (0.120, 0.0190),
            (0.200, 0.0170), (0.235, 0.0165), (0.300, 0.0172), (0.360, 0.0180), (0.372, 0.0210),
            (0.392, 0.0320), (0.411, 0.0395), (0.435, 0.0420), (0.458, 0.0400), (0.480, 0.0330),
            (0.496, 0.0245), (0.505, 0.0160)]

def torch_radius(s):
    s = max(0.0, min(TORCH_LEN, s))
    for i in range(len(_TORCH_R) - 1):
        s0, r0 = _TORCH_R[i]; s1, r1 = _TORCH_R[i + 1]
        if s <= s1:
            return r0 + (r1 - r0) * (s - s0) / max(1e-9, s1 - s0)
    return _TORCH_R[-1][1]

def _make_empty(name, coll, parent=None, loc=(0, 0, 0)):
    e = bpy.data.objects.new(name, None)
    e.empty_display_size = 0.08
    e.location = loc
    coll.objects.link(e)
    if parent is not None:
        e.parent = parent
    return e

def build_torch(prop_coll, fx_coll):
    root = _make_empty('PROP_Torch', prop_coll)
    # wood handle mesh local butt->head
    B = Builder('PROP_Torch_Handle')
    pts = []; rad = []
    for i in range(27):
        s = 0.055 + (0.368 - 0.055) * i / 26
        pts.append(Vector((0, 0, s))); rad.append(torch_radius(s))
    v, f = tube(pts, rad, sides=12, round_ends=True)
    B.add(v, f, 'MAT_Torch_Wood', {})
    # pommel cloth wrap
    pts = []; rad = []
    for i in range(10):
        s = 0.0 + 0.058 * i / 9
        pts.append(Vector((0, 0, s))); rad.append(torch_radius(s) + 0.0022)
    v, f = tube(pts, rad, sides=12, round_ends=True)
    B.add(v, f, 'MAT_Torch_Pommel', {})
    for s in (0.018, 0.048, 0.233, 0.345):
        v, f = torus((0, 0, s), torch_radius(s) + 0.0022, 0.0032, axis=(0, 0, 1), segs=14, sides=6)
        B.add(v, f, 'MAT_Torch_Cord', {})
    h = B.finish(prop_coll); h.parent = root
    # oilcloth wrapped head
    H = Builder('PROP_Torch_Head')
    pts = []; rad = []
    for i in range(20):
        s = 0.366 + (0.505 - 0.366) * i / 19
        pts.append(Vector((0, 0, s))); rad.append(torch_radius(s) + 0.0010)
    v, f = tube(pts, rad, sides=14, round_ends=True)
    H.add(v, f, 'MAT_Torch_Head', {})
    for s in (0.380, 0.402, 0.426, 0.450, 0.474, 0.492):
        rr = torch_radius(s) + 0.0018
        pts = [Vector((rr * 0.98 * math.cos(TAU * j / 18), rr * 0.98 * math.sin(TAU * j / 18), s + 0.006 * math.sin(TAU * j / 18 * 2 + s * 40))) for j in range(19)]
        v, f = tube(pts, [0.0032] * len(pts), sides=5, round_ends=False)
        H.add(v, f, 'MAT_Torch_HeadBand' if s not in (0.426, 0.450) else 'MAT_Torch_Cord', {})
    # cross leather cord
    for ang in (0.5, 0.5 + math.pi / 2):
        pts = []
        for j in range(20):
            t = j / 19
            s = 0.378 + 0.105 * t
            rr = torch_radius(s) + 0.0035
            th = ang + t * 3.2
            pts.append(Vector((rr * math.cos(th), rr * math.sin(th), s)))
        v, f = tube(pts, [0.0042] * len(pts), sides=6, round_ends=True)
        H.add(v, f, 'MAT_Torch_Cord', {})
    hd = H.finish(prop_coll); hd.parent = root
    # flame group
    flame_root = _make_empty('FX_Torch_Flame', fx_coll, parent=root, loc=(0, 0, TORCH_HEAD_ANCHOR_Z))
    for nm, Hh, Rr, mat, off in [('FX_Torch_Flame_Core', 0.135, 0.024, 'MAT_Flame_Core', 0.0),
                                 ('FX_Torch_Flame_Mid', 0.190, 0.040, 'MAT_Flame_Mid', 0.004),
                                 ('FX_Torch_Flame_Outer', 0.235, 0.055, 'MAT_Flame_Outer', -0.003)]:
        rings = []
        for i in range(13):
            t = i / 12
            z = Hh * t
            r = Rr * (math.sin(math.pi * min(1.0, t * 1.02)) ** 0.72) * (1.0 - 0.55 * t) + 0.0015
            if i == 0: r = 0.012
            cx = 0.016 * math.sin(t * 2.6) * t + off + (0.006 if 'Mid' in nm else 0.0) * t
            cy = 0.006 * math.sin(t * 4.0) * t
            rings.append(ellipse_ring(z, r, r * 0.9, cx=cx, cy=cy, segs=12))
        v, f = loft(rings, close_ends=True)
        FB = Builder(nm); FB.add(v, f, mat, {})
        fo = FB.finish(fx_coll); fo.parent = flame_root
    # embers clustered around head
    EB = Builder('FX_Torch_Embers')
    rng = random.Random(4649)
    for i in range(20):
        s = rng.uniform(0.43, 0.503)
        rr = torch_radius(s) * rng.uniform(0.82, 1.03)
        th = rng.uniform(0, TAU)
        c = (rr * math.cos(th), rr * math.sin(th), s)
        size = rng.uniform(0.0045, 0.0105)
        v, f = ellipsoid(c, (size * rng.uniform(0.8, 1.3), size, size * rng.uniform(0.7, 1.2)), segs=6, rings=4)
        EB.add(v, f, 'MAT_Ember_Hot' if i % 3 == 0 else 'MAT_Ember', {})
    eo = EB.finish(fx_coll); eo.parent = root
    SB = Builder('FX_Torch_Ember_Specks')
    for i in range(16):
        th = rng.uniform(0, TAU); rr = torch_radius(0.49) * rng.uniform(1.05, 1.8)
        c = (rr * math.cos(th), rr * math.sin(th), rng.uniform(0.50, 0.62))
        size = rng.uniform(0.0022, 0.0045)
        v, f = ellipsoid(c, (size, size, size * 1.6), segs=5, rings=3)
        SB.add(v, f, 'MAT_Ember_Hot' if i % 2 == 0 else 'MAT_Ember', {})
    so = SB.finish(fx_coll); so.parent = root
    # smoke puffs (local +Z is re-oriented to world-up by the animation bake so the wisp rises even when the torch lies flat)
    smoke = []
    for k, (hmax, r0, ph) in enumerate([(0.72, 0.0145, 0.0), (0.55, 0.0115, 1.7), (0.38, 0.0085, 3.1)]):
        pts = []; rad = []
        for i in range(14):
            t = i / 13
            pts.append(Vector((0.085 * t ** 1.4 * math.sin(t * 4.2 + ph) + 0.028 * t * math.sin(t * 9 + ph), 0.065 * t ** 1.3 * math.sin(t * 3.1 + ph * 1.3), 0.03 + hmax * t)))
            rad.append(0.006 + r0 * (0.35 + 0.65 * math.sin(math.pi * min(1.0, t * 1.05)) ** 0.8) * t ** 0.35)
        v, f = tube(pts, rad, sides=10, round_ends=False)
        SB2 = Builder('FX_Torch_Smoke_%02d' % (k + 1)); SB2.add(v, f, 'MAT_Torch_Smoke', {})
        so2 = SB2.finish(fx_coll); so2.parent = root
        smoke.append(so2)
    # light anchor (empty)
    anch = _make_empty('FX_Torch_LightAnchor', fx_coll, parent=root, loc=(0, 0, TORCH_HEAD_ANCHOR_Z))
    return {'root': root, 'handle': h, 'head': hd, 'flame_root': flame_root, 'embers': eo, 'specks': so, 'light_anchor': anch, 'smoke': smoke}

# ---------------------------------------------------------------------------
# Brush
# ---------------------------------------------------------------------------
BRUSH_LEN = 0.233

def build_brush(prop_coll):
    root = _make_empty('PROP_Brush', prop_coll)
    B = Builder('PROP_Brush_Handle')
    pts = [Vector((0, 0, 0.002 + (0.150 - 0.002) * i / 9)) for i in range(10)]
    rad = [0.0068 + 0.0016 * smoothstep(i / 9) for i in range(10)]
    v, f = tube(pts, rad, sides=10, round_ends=True)
    B.add(v, f, 'MAT_Brush_Wood', {})
    # subtle hanging eyelet ring at butt
    v, f = torus((0, 0, 0.0005), 0.0050, 0.0015, axis=(0, 1, 0), segs=10, sides=5)
    B.add(v, f, 'MAT_Brush_Ferrule', {})
    ho = B.finish(prop_coll); ho.parent = root
    F = Builder('PROP_Brush_Ferrule')
    pts = [Vector((0, 0, 0.150 + 0.038 * i / 6)) for i in range(7)]
    rad = [0.0088, 0.0096, 0.0102, 0.0107, 0.0110, 0.0112, 0.0110]
    v, f = tube(pts, rad, sides=12, round_ends=False)
    F.add(v, f, 'MAT_Brush_Ferrule', {})
    for s in (0.153, 0.184):
        v, f = torus((0, 0, s), 0.0104, 0.0014, axis=(0, 0, 1), segs=12, sides=5)
        F.add(v, f, 'MAT_Brush_Ferrule', {})
    fo = F.finish(prop_coll); fo.parent = root
    Br = Builder('PROP_Brush_Bristles')
    pts = [Vector((0, 0, s)) for s in (0.187, 0.192, 0.200, 0.210, 0.220, 0.228, 0.233)]
    rad = [0.0080, 0.0102, 0.0122, 0.0134, 0.0124, 0.0085, 0.0022]
    v, f = tube(pts, rad, sides=12, round_ends=True)
    Br.add(v, f, 'MAT_Brush_Bristle', {})
    pts = [Vector((0.0, 0.0, s)) for s in (0.210, 0.222, 0.231, 0.2335)]
    rad = [0.0032, 0.0052, 0.0040, 0.0012]
    v, f = tube(pts, rad, sides=8, round_ends=True)
    Br.add(v, f, 'MAT_Brush_BristleTip', {})
    bo = Br.finish(prop_coll); bo.parent = root
    return {'root': root, 'handle': ho, 'ferrule': fo, 'bristles': bo}

# ---------------------------------------------------------------------------
# Cave environment
# ---------------------------------------------------------------------------
def _rocknoise(x, z, seed=0.0):
    return (0.50 * math.sin(x * 1.7 + seed + 0.6 * math.sin(z * 2.3)) + 0.28 * math.sin(z * 3.1 + seed * 1.7 + 0.8 * math.sin(x * 2.9)) +
            0.16 * math.sin(x * 5.3 + z * 4.1 + seed * 2.2) + 0.06 * math.sin(x * 11.0 - z * 9.0 + seed))

def back_offset(x, z):
    # deeper (+y) rock bulge; calm around mural zone
    mx = 1.0 - smoothstep((abs(x - 0.1) - 2.9) / 1.1)
    mz = smoothstep((z - 0.2) / 0.7) * (1.0 - smoothstep((z - 3.1) / 0.9))
    calm = mx * mz
    n = _rocknoise(x, z, 0.4)
    edge = smoothstep((z + 0.1) / 0.6) * (1.0 - smoothstep((z - 4.6) / 0.8))
    return (0.070 * n + 0.035 * _rocknoise(x * 2.1, z * 2.1, 1.3)) * calm + (0.52 * n + 0.14 * _rocknoise(x * 3.0, z * 3.0, 2.1)) * (1 - calm) * edge

def back_y(x, z):
    return WALL_Y + back_offset(x, z)

def mural_y(x, z):
    return back_y(x, z) - 0.022

def _grid_obj(name, nx, ny, fn, mat, coll, smooth=True):
    verts = []; faces = []
    for j in range(ny + 1):
        for i in range(nx + 1):
            u = i / nx; v = j / ny
            verts.append(fn(u, v))
    for j in range(ny):
        for i in range(nx):
            a = j * (nx + 1) + i
            faces.append((a, a + 1, a + nx + 2, a + nx + 1))
    B = Builder(name); B.add(verts, faces, mat, {}, smooth=smooth)
    return B.finish(coll)

def floor_z(x, y):
    ix = 1.0 - smoothstep((abs(x) - 2.15) / 1.0)
    iy = smoothstep((y + 3.25) / 0.8) * (1.0 - smoothstep((y - 2.05) / 0.6))
    inside = ix * iy
    n = 0.45 * _rocknoise(x * 1.3, y * 1.3, 0.9) + 0.22 * _rocknoise(x * 2.7, y * 2.7, 2.5) + 0.35
    h = max(-0.02, n) * 0.42
    return h * (1.0 - inside)

def build_cave(coll, fx_coll):
    # floor
    _grid_obj('ENV_Floor', 38, 38, lambda u, v: (-5.0 + 10.0 * u, -6.2 + 10.9 * v, floor_z(-5.0 + 10.0 * u, -6.2 + 10.9 * v)), 'MAT_Rock_Floor', coll)
    # back wall
    _grid_obj('ENV_Wall_Back', 44, 26, lambda u, v: (-5.2 + 10.4 * u, back_y(-5.2 + 10.4 * u, -0.1 + 5.8 * v), -0.1 + 5.8 * v), 'MAT_Rock_Wall', coll)
    # side walls
    def lw(u, v):
        y = -5.8 + 10.4 * u; z = -0.1 + 5.7 * v
        return (-4.6 - 0.45 * _rocknoise(y * 1.1, z * 1.1, 3.0) - 0.15 * _rocknoise(y * 2.6, z * 2.6, 4.2), y, z)
    def rw(u, v):
        y = -5.8 + 10.4 * u; z = -0.1 + 5.7 * v
        return (4.7 + 0.45 * _rocknoise(y * 1.1, z * 1.1, 5.0) + 0.15 * _rocknoise(y * 2.6, z * 2.6, 6.2), y, z)
    _grid_obj('ENV_Wall_Left', 18, 22, lw, 'MAT_Rock_Wall', coll)
    _grid_obj('ENV_Wall_Right', 18, 22, rw, 'MAT_Rock_Wall', coll)
    def ceil(u, v):
        x = -4.9 + 9.8 * u; y = -5.8 + 10.6 * v
        hole = math.exp(-(((x - 0.78) / 0.55) ** 2 + ((y - 1.05) / 0.42) ** 2))
        return (x, y, 5.35 - hole * 1.6 + (1 - hole) * (0.45 * _rocknoise(x * 1.2, y * 1.2, 7.1) + 0.18 * _rocknoise(x * 2.8, y * 2.8, 8.0)))
    _grid_obj('ENV_Ceiling', 26, 26, ceil, 'MAT_Rock_Wall', coll)
    # sky fissure glow on ceiling hole
    v = [(-0.25, 0.62, 4.95), (0.55, 0.58, 4.92), (1.45, 0.72, 4.9), (1.75, 1.0, 4.9), (1.3, 1.38, 4.92), (0.45, 1.5, 4.95), (-0.1, 1.15, 4.98)]
    B = Builder('ENV_Sky_Fissure'); B.add(v, [tuple(range(len(v)))], 'MAT_Fissure_Glow', {})
    B.finish(coll)
    # visible fissure glow strip on upper right back wall, partly framed by S04
    fv = []; ff = []
    rng = random.Random(88)
    pts = [(1.08, 2.38), (1.22, 2.48), (1.38, 2.44), (1.52, 2.57), (1.68, 2.53), (1.85, 2.63)]
    for i, (x, z) in enumerate(pts):
        w = 0.05 + 0.035 * math.sin(i * 1.7) + 0.01
        fv.append((x, back_y(x, z - w) - 0.018, z - w)); fv.append((x, back_y(x, z + w) - 0.018, z + w))
    for i in range(len(pts) - 1):
        ff.append((i * 2, i * 2 + 1, i * 2 + 3, i * 2 + 2))
    FB = Builder('ENV_Fissure_Glow'); FB.add(fv, ff, 'MAT_Fissure_Glow', {})
    fiss = FB.finish(coll)
    # foreground rocks
    Fg = Builder('ENV_Fg_Rocks')
    for (c, r, seed) in [((-1.32, -2.05, -0.08), (0.40, 0.34, 0.52), 1.0), ((1.20, -2.30, -0.08), (0.34, 0.32, 0.62), 2.0),
                         ((-2.25, -1.55, 0.0), (0.46, 0.40, 0.75), 3.0), ((2.15, -1.75, 0.0), (0.52, 0.44, 0.9), 4.0),
                         ((-0.3, -2.85, -0.13), (0.36, 0.24, 0.20), 5.0)]:
        v, f = ellipsoid((0, 0, 0), r, segs=12, rings=8)
        nv = []
        for p in v:
            n = 1.0 + 0.16 * _rocknoise(p[0] * 3.1 + seed, p[2] * 3.1 + seed * 2.0, seed) + 0.06 * math.sin(p[1] * 9 + seed)
            nv.append((c[0] + p[0] * n, c[1] + p[1] * n * 0.85, c[2] + p[2] * n))
        # flatten underside below floor
        Fg.add(nv, f, 'MAT_Rock_Fg', {})
    Fg.finish(coll)
    # puddle
    P = Builder('ENV_Puddle')
    v, f = ellipsoid((0, 0, 0), (0.50, 0.315, 0.007), segs=30, rings=6)
    P.add([(x - 0.70, y - 1.42, max(0.004, z + 0.004)) for x, y, z in v], f, 'MAT_Puddle', {})
    P.finish(coll)
    R = Builder('FX_Ripples')
    for rr, rr2, w in [(0.055, 0.0020, 2), (0.105, 0.0022, 4), (0.165, 0.0018, 6)]:
        v, f = torus((0, 0, 0), rr, w * 0.0012, axis=(0, 0, 1), segs=26, sides=5, R2=rr * 0.63)
        R.add([(x - 0.68, y - 1.40, 0.0135) for x, y, z in v], f, 'MAT_Ripple', {})
    R.finish(fx_coll)
    # sky shaft cones (translucent emissive layers) : upper right -> jar
    Sh = Builder('FX_Sky_Shaft')
    top = Vector((1.20, 1.22, 4.85)); bot = Vector((0.12, -0.02, 0.93))
    axis = (bot - top).normalized()
    for (rad_top, rad_bot, length_frac, off) in [(0.42, 0.26, 0.94, 0.0), (0.26, 0.17, 0.86, 0.02), (0.13, 0.09, 0.80, -0.01)]:
        p1 = top + axis * (0.04 + off); p2 = top + (bot - top) * length_frac
        rings = []
        for i in range(9):
            t = i / 8
            c = p1.lerp(p2, t)
            r = rad_top + (rad_bot - rad_top) * t
            # ring perpendicular to axis
            ref = Vector((0, 1, 0)); ux = axis.cross(ref).normalized(); uy = axis.cross(ux).normalized()
            rings.append([c + ux * (r * math.cos(TAU * j / 18)) + uy * (r * math.sin(TAU * j / 18)) for j in range(18)])
        v, f = loft(rings, close_ends=False)
        Sh.add(v, f, 'MAT_Shaft', {})
    sh = Sh.finish(fx_coll)

def build_mural(coll):
    B = Builder('ENV_Mural')
    layer = [0]
    def add_poly2d(points2d, mat, cx, cz, sc=1.0, rot=0.0):
        layer[0] += 1
        off = 0.004 + (layer[0] % 13) * 0.0007
        cr, sr = math.cos(rot), math.sin(rot)
        vs = []
        for u, v in points2d:
            x = cx + sc * (u * cr - v * sr); z = cz + sc * (u * sr + v * cr)
            vs.append((x, mural_y(x, z) - off, z))
        B.add(vs, [tuple(range(len(vs)))], mat, {}, smooth=False)
    def ribbon(pts, widths, mat, cx, cz, sc=1.0, rot=0.0):
        cr, sr = math.cos(rot), math.sin(rot)
        left = []; right = []
        pts = [Vector((p[0], p[1])) for p in pts]
        for i, p in enumerate(pts):
            if i == 0: t = pts[1] - pts[0]
            elif i == len(pts) - 1: t = pts[-1] - pts[-2]
            else: t = pts[i + 1] - pts[i - 1]
            t.normalize()
            perp = Vector((-t.y, t.x))
            w = widths[i] if isinstance(widths, (list, tuple)) else widths
            left.append(p + perp * w * 0.5); right.append(p - perp * w * 0.5)
        poly = [tuple(p) for p in left] + [tuple(p) for p in reversed(right)]
        add_poly2d(poly, mat, cx, cz, sc, rot)
    def ell(cx0, cz0, rx, rz, mat, cx, cz, sc=1.0, rot=0.0, n=14):
        pts = []
        for j in range(n):
            a = TAU * j / n
            pts.append((cx0 + rx * math.cos(a), cz0 + rz * math.sin(a)))
        add_poly2d(pts, mat, cx, cz, sc * 1.0, rot)
    # -------- spiral sun --------
    scx, scz = 0.50, 2.04
    ell(0, 0, 0.245, 0.245, 'MAT_Mural_DeepRed', scx, scz, n=30)
    ell(0, 0.004, 0.195, 0.195, 'MAT_Mural_Yellow', scx, scz, n=28)
    # spiral ribbon (pale) from centre outward
    pts = []; ws = []
    turns = 2.25
    for i in range(58):
        t = i / 57
        ang = TAU * turns * t + 0.6
        rr = 0.176 * t
        pts.append((rr * math.cos(ang), rr * math.sin(ang))); ws.append(0.006 + 0.020 * smoothstep(min(1.0, t * 4)))
    ribbon(pts, ws, 'MAT_Mural_Charcoal', scx, scz)
    ell(0, 0, 0.030, 0.030, 'MAT_Mural_Charcoal', scx, scz, n=12)
    # centre highlight spiral
    pts = []; ws = []
    for i in range(40):
        t = i / 39
        ang = TAU * turns * t + 0.6 + 0.18
        rr = 0.060 + 0.150 * t
        pts.append((rr * math.cos(ang), rr * math.sin(ang))); ws.append(0.018 * (1 - 0.3 * t))
    ribbon(pts, ws, 'MAT_Mural_Cream', scx, scz)
    # rays
    for k in range(16):
        ang = TAU * k / 16 + 0.12
        r0 = 0.258; r1 = 0.335 + 0.045 * (k % 3 == 0) + 0.02 * math.sin(k * 2.1)
        a = (r0 * math.cos(ang), r0 * math.sin(ang)); b = (r1 * math.cos(ang + 0.035), r1 * math.sin(ang + 0.035))
        ribbon([a, b], [0.030, 0.012], 'MAT_Mural_Charcoal' if k % 2 == 0 else 'MAT_Mural_Red', scx, scz)
    for k in range(16):
        ang = TAU * k / 16 + 0.12 + TAU / 32
        ell(0.285 * math.cos(ang), 0.285 * math.sin(ang), 0.014, 0.014, 'MAT_Mural_Pale', scx, scz, n=8)
    # -------- handprints --------
    def handprint(cx, cz, sc, rot, mat, halo=None, layer_off=0.0):
        if halo is not None:
            ell(0.006, 0.022, 0.070, 0.090, halo, cx, cz, sc, rot, n=18)
            ell(0.040, 0.055, 0.038, 0.040, halo, cx, cz, sc, rot, n=12)
        ell(0.0, 0.0, 0.031, 0.035, mat, cx, cz, sc, rot, n=14)
        ell(0.021, -0.016, 0.021, 0.025, mat, cx, cz, sc, rot, n=10)
        fingers = [((0.022, 0.028), (0.036, 0.070), 0.018), ((0.008, 0.034), (0.012, 0.084), 0.019),
                   ((-0.007, 0.034), (-0.012, 0.078), 0.018), ((-0.021, 0.026), (-0.034, 0.062), 0.015),
                   ((0.026, -0.008), (0.058, 0.016), 0.020)]
        for a, b, w in fingers:
            mid = ((a[0] + b[0]) * 0.5, (a[1] + b[1]) * 0.5)
            ribbon([(a[0], a[1] - 0.004), (mid[0] + (b[0]-a[0])*0.06, mid[1]), (b[0], b[1] - 0.006), (b[0] + (b[0]-a[0])*0.07, b[1] + 0.002)],
                   [w * 0.72, w, w * 0.82, w * 0.32], mat, cx, cz, sc, rot)
    handprint(-1.12, 2.06, 1.03, 0.22, 'MAT_Mural_Red', halo='MAT_Mural_Burgundy')
    handprint(-0.90, 1.915, 0.92, -0.16, 'MAT_Mural_Yellow', halo='MAT_Mural_Burgundy')
    handprint(-0.82, 2.165, 0.98, 0.42, 'MAT_Mural_Charcoal')
    handprint(-0.60, 2.03, 0.88, -0.28, 'MAT_Mural_Pale', halo='MAT_Mural_DeepRed')
    handprint(-0.47, 2.245, 0.80, 0.15, 'MAT_Mural_Red')
    handprint(-1.27, 1.87, 0.72, -0.38, 'MAT_Mural_Charcoal')
    # negative stencil: dark pigment blot with un-painted hand shape
    ell(-1.30, 1.97, 0.060, 0.080, 'MAT_Mural_Burgundy', 0.0, 0.0, 1.0, 0.3, n=16)
    # -------- ibex --------
    icx, icz, isc, irot = 1.46, 1.89, 1.0, -0.06
    def irib(pts, widths, mat): ribbon(pts, widths, mat, icx, icz, isc, irot)
    def iell(u, v, rx, rz, mat, rr=0.0): ell(u, v, rx, rz, mat, icx, icz, isc, irot + rr, n=16)
    # far legs (darker)
    irib([(-0.12, -0.03), (-0.18, -0.15), (-0.13, -0.27), (-0.155, -0.292)], [0.060, 0.038, 0.022, 0.014], 'MAT_Mural_DeepRed')
    irib([(0.145, 0.00), (0.215, -0.14), (0.195, -0.28), (0.22, -0.30)], [0.066, 0.040, 0.022, 0.014], 'MAT_Mural_DeepRed')
    # body
    iell(0.0, 0.035, 0.255, 0.102, 'MAT_Mural_Red', -0.10)
    iell(-0.055, 0.015, 0.19, 0.060, 'MAT_Mural_DeepRed', -0.08)
    # tail
    irib([(0.235, 0.06), (0.29, 0.025), (0.305, -0.01)], [0.045, 0.030, 0.010], 'MAT_Mural_Charcoal')
    # near legs (ochre)
    irib([(-0.145, -0.035), (-0.28, -0.115), (-0.30, -0.255), (-0.335, -0.282)], [0.066, 0.042, 0.024, 0.014], 'MAT_Mural_Yellow')
    irib([(0.155, 0.02), (0.295, -0.07), (0.385, -0.165), (0.41, -0.19)], [0.072, 0.044, 0.026, 0.014], 'MAT_Mural_Yellow')
    # hooves
    for u, v, r in [(-0.150, -0.286, 0.075), (0.215, -0.294, 0.075), (-0.332, -0.276, -0.25), (0.406, -0.184, -0.4)]:
        iell(u, v, 0.030, 0.016, 'MAT_Mural_Charcoal', r)
    # neck & head
    irib([(-0.15, 0.075), (-0.205, 0.11), (-0.265, 0.14)], [0.125, 0.10, 0.075], 'MAT_Mural_Red')
    iell(-0.292, 0.138, 0.062, 0.044, 'MAT_Mural_Red', 0.22)
    irib([(-0.315, 0.13), (-0.35, 0.108), (-0.365, 0.095)], [0.060, 0.045, 0.030], 'MAT_Mural_Red')
    iell(-0.368, 0.095, 0.017, 0.013, 'MAT_Mural_Charcoal', 0.2)
    iell(-0.305, 0.151, 0.0075, 0.0075, 'MAT_Mural_Charcoal')
    # ear
    irib([(-0.262, 0.165), (-0.225, 0.185), (-0.20, 0.183)], [0.030, 0.026, 0.008], 'MAT_Mural_DeepRed')
    # beard
    irib([(-0.322, 0.105), (-0.33, 0.065), (-0.318, 0.035)], [0.026, 0.022, 0.006], 'MAT_Mural_Charcoal')
    # horns: two long backswept arcs
    horn = [(-0.285, 0.172), (-0.28, 0.235), (-0.24, 0.292), (-0.17, 0.33), (-0.08, 0.338), (0.0, 0.322), (0.035, 0.35)]
    irib(horn, [0.036, 0.036, 0.033, 0.029, 0.024, 0.016, 0.006], 'MAT_Mural_Charcoal')
    horn2 = [(-0.268, 0.17), (-0.25, 0.222), (-0.20, 0.275), (-0.125, 0.303), (-0.04, 0.305), (0.02, 0.292), (0.05, 0.312)]
    irib(horn2, [0.032, 0.032, 0.029, 0.025, 0.020, 0.013, 0.005], 'MAT_Mural_Charcoal')
    # ridge marks on horn
    for k in range(5):
        u = -0.255 + k * 0.035; v = 0.235 + 0.055 * math.sin(k * 0.55 + 0.3)
        irib([(u, v - 0.02), (u + 0.02, v + 0.022)], [0.010, 0.006], 'MAT_Mural_DeepRed')
    # -------- dots / wave border --------
    for row, zbase in enumerate([1.42, 2.60]):
        pts = []; ws = []
        for i in range(43):
            x = -2.15 + 4.3 * i / 42
            v = 0.028 * math.sin(i * TAU / 8.0 + row * 1.1)
            pts.append((x, zbase + v)); ws.append(0.014 + 0.006 * math.sin(i * 0.9))
        ribbon(pts, ws, 'MAT_Mural_Charcoal' if row == 0 else 'MAT_Mural_DeepRed', 0.0, 0.0, 1.0, 0.0)
        for i in range(31):
            x = -2.1 + 4.2 * i / 30
            z = zbase + (0.085 if row == 0 else -0.082) + 0.012 * (i % 2)
            ell(x, z, 0.020 + 0.006 * (i % 3 == 0), 0.020 + 0.006 * (i % 3 == 0), ['MAT_Mural_Yellow', 'MAT_Mural_Red', 'MAT_Mural_Pale'][i % 3], 0.0, 0.0, n=9)
    return B.finish(coll)

def build_env(env_coll, fx_coll):
    plinth = build_plinth(env_coll)
    build_cave(env_coll, fx_coll)
    build_mural(env_coll)
    # rework2: no bench, no stepped riser. Both figures stand on the real cave floor.
    return {'plinth': plinth}