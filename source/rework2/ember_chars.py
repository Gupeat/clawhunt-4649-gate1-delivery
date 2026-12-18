"""EMBER Gate1: stylized 3D characters A (A-Yan, elder guide) and B (Xiaoman, young recorder/restorer).
Genuine geometry, armature-skinned body/hands with independent fingers, facial expression bones."""
import bpy, math
from mathutils import Vector, Matrix, Quaternion
from ember_lib import *
from ember_rig import skel_spec, build_armature, Rig, FINGER_NAMES

# pocket constants in B template coords (scaled by S_B for armature space)
POCKET_CENTER_T = Vector((0.1007, -0.1028, 1.192))
POCKET_PHI_T = math.radians(26.3)
POCKET_SIZE_T = (0.078, 0.012, 0.086)
POCKET_ROOT_T = Vector((0.100, -0.112, 1.300))   # brush butt when seated
POCKET_AXIS_T = Vector((-0.045, -0.12, -1.0)).normalized()
POCKET_BONE = 'spine_03'

def _torso_weights(S):
    centers = [(0.94, 'pelvis'), (1.035, 'spine_01'), (1.12, 'spine_02'), (1.225, 'spine_03')]
    def w(v):
        zt = v.z / S
        if zt <= centers[0][0]: return {centers[0][1]: 1.0}
        if zt >= centers[-1][0]: return {centers[-1][1]: 1.0}
        for i in range(len(centers) - 1):
            z0, b0 = centers[i]; z1, b1 = centers[i + 1]
            if zt <= z1:
                t = (zt - z0) / (z1 - z0)
                return {b0: 1 - t, b1: t}
        return {centers[-1][1]: 1.0}
    return w

def _torso_rings(char, S):
    # template-space rings (z, a, b, cy)
    if char == 'A':
        prof = [(0.855, 0.152, 0.102, 0.004), (0.885, 0.158, 0.106, 0.004), (0.93, 0.148, 0.100, 0.002),
                (0.98, 0.129, 0.089, 0.0), (1.035, 0.141, 0.096, 0.0), (1.09, 0.156, 0.110, -0.003),
                (1.14, 0.166, 0.116, -0.005), (1.19, 0.174, 0.120, -0.005), (1.235, 0.180, 0.116, -0.002),
                (1.272, 0.178, 0.106, 0.002), (1.298, 0.162, 0.092, 0.005), (1.312, 0.100, 0.076, 0.005),
                (1.322, 0.064, 0.060, 0.004)]
    else:
        prof = [(0.865, 0.146, 0.100, 0.004), (0.90, 0.150, 0.102, 0.003), (0.94, 0.134, 0.094, 0.001),
                (0.985, 0.117, 0.085, 0.0), (1.035, 0.127, 0.091, 0.0), (1.085, 0.140, 0.100, -0.002),
                (1.135, 0.149, 0.106, -0.003), (1.185, 0.155, 0.110, -0.003), (1.23, 0.158, 0.106, -0.001),
                (1.268, 0.152, 0.094, 0.002), (1.292, 0.132, 0.084, 0.004), (1.305, 0.086, 0.070, 0.004),
                (1.316, 0.060, 0.057, 0.004)]
    return [(z * S, a * S, b * S, cy * S) for z, a, b, cy in prof]

def _torso_front_y(char, zt, xt):
    keys = [(1.0, 0.118, 0.086), (1.185, 0.155, 0.110), (1.23, 0.158, 0.106), (1.268, 0.152, 0.094)] if char == 'B' else \
           [(1.0, 0.135, 0.091), (1.19, 0.174, 0.120), (1.235, 0.180, 0.116), (1.272, 0.178, 0.106)]
    for i in range(len(keys) - 1):
        z0, a0, b0 = keys[i]; z1, a1, b1 = keys[i + 1]
        if zt <= z1:
            t = max(0.0, (zt - z0) / (z1 - z0))
            a = a0 + (a1 - a0) * t; b = b0 + (b1 - b0) * t
            break
    else:
        a, b = keys[-1][1], keys[-1][2]
    val = max(0.0, 1.0 - (xt / a) ** 2)
    return -b * math.sqrt(val) - 0.003

def _add_body(BD, char, spec, S):
    hs = spec['hs']
    skin = 'MAT_%s_Skin' % char; skin_sh = 'MAT_%s_SkinShade' % char; lip = 'MAT_%s_Lip' % char
    tw = _torso_weights(S)
    def el(c, r, mat, w, segs=14, rings=9, R=None):
        cc = Vector(c) * S; rr = (r[0] * S, r[1] * S, r[2] * S)
        v, f = ellipsoid(cc, rr, segs=segs, rings=rings, R=R)
        BD.add(v, f, mat, w)
    def tb(points, radii, mat, w, sides=8, round_ends=True):
        pts = [Vector(p) * S for p in points]
        rr = [q * S for q in radii]
        v, f = tube(pts, rr, sides=sides, round_ends=round_ends)
        BD.add(v, f, mat, w)
    skel = generic_edges = None
    # ---------------- torso ----------------
    rings = _torso_rings(char, S)
    if char == 'A':
        base_rings = [ellipse_ring(z, a, b, cy=cy, segs=26) for z, a, b, cy in rings]
        v, f = loft(base_rings, close_ends=True)
        BD.add(v, f, 'MAT_A_Rust', tw)
        # inner shirt/base torso in teal-like dark for B
        inner = [(z * S, a * S * 0.955, b * S * 0.955, cy * S) for z, a, b, cy in rings]
        v, f = loft([ellipse_ring(z, a, b, cy=cy, segs=22) for z, a, b, cy in inner], close_ends=True)
        BD.add(v, f, 'MAT_A_Shirt', tw)
        # V shirt opening at chest front
        el((0, -0.102, 1.205), (0.047, 0.024, 0.090), 'MAT_A_Shirt', tw)
        # turned collar and lapels
        for side in (1, -1):
            el((side * 0.060, -0.098, 1.248), (0.034, 0.022, 0.083), 'MAT_A_RustDark', tw, R=rot_y(side * 0.42) @ rot_x(-0.12))
            el((side * 0.046, 0.030, 1.302), (0.050, 0.040, 0.030), 'MAT_A_RustDark', tw, R=rot_y(side * -0.35))
        v, f = torus((0, 0.006 * S, 1.296 * S), 0.076 * S, 0.020 * S, axis=(0, 0, 1), segs=24, sides=8, R2=0.070 * S)
        BD.add(v, f, 'MAT_A_RustDark', tw)
        # belt + buckle + hem
        v, f = torus((0, 0, 0.985 * S), 0.132 * S, 0.016 * S, axis=(0, 0, 1), segs=28, sides=8, R2=0.094 * S)
        BD.add(v, f, 'MAT_A_Belt', tw)
        v, f = box((0, -0.103 * S, 0.985 * S), (0.048 * S, 0.016 * S, 0.036 * S))
        BD.add(v, f, 'MAT_A_Buckle', {'pelvis': 1.0}, smooth=False)
        v, f = torus((0, 0.002 * S, 0.888 * S), 0.154 * S, 0.022 * S, axis=(0, 0, 1), segs=28, sides=8, R2=0.108 * S)
        BD.add(v, f, 'MAT_A_RustDark', {'pelvis': 1.0})
        # jacket pocket flaps
        for side in (1, -1):
            el((side * 0.108, -0.111, 1.06), (0.040, 0.014, 0.022), 'MAT_A_RustDark', tw, R=rot_z(side * 0.36) @ rot_y(side * 0.15))
    else:
        # B: teal shirt under a brown leather vest
        inner = [(z * S, a * S * 0.975, b * S * 0.975, cy * S) for z, a, b, cy in rings]
        v, f = loft([ellipse_ring(z, a, b, cy=cy, segs=24) for z, a, b, cy in inner], close_ends=True)
        BD.add(v, f, 'MAT_B_Teal', tw)
        vprof = [(0.905, 0.152, 0.108, 0.003), (0.935, 0.154, 0.108, 0.002), (0.975, 0.136, 0.096, 0.0),
                 (1.03, 0.139, 0.099, 0.0), (1.085, 0.151, 0.107, -0.002), (1.135, 0.160, 0.113, -0.003),
                 (1.185, 0.166, 0.117, -0.003), (1.23, 0.168, 0.112, -0.001), (1.262, 0.156, 0.098, 0.002),
                 (1.276, 0.112, 0.084, 0.003)]
        v, f = loft([ellipse_ring(z * S, a * S, b * S, cy=cy * S, segs=26) for z, a, b, cy in vprof], close_ends=True)
        BD.add(v, f, 'MAT_B_Vest', tw)
        # teal center placket
        el((0, -0.112, 1.10), (0.040, 0.020, 0.150), 'MAT_B_Teal', tw)
        # rolled teal collar (turned out)
        v, f = torus((0, 0.004 * S, 1.296 * S), 0.072 * S, 0.019 * S, axis=(0, 0, 1), segs=24, sides=8, R2=0.066 * S)
        BD.add(v, f, 'MAT_B_Teal', tw)
        for side in (1, -1):
            el((side * 0.052, -0.077, 1.266), (0.036, 0.020, 0.052), 'MAT_B_Indigo', tw, R=rot_y(side * 0.38) @ rot_x(-0.15))
        # vest front trims along opening
        for side in (1, -1):
            pts = []; radii = []
            for i in range(11):
                zt = 0.965 + (1.245 - 0.965) * i / 10
                xt = side * (0.047 + 0.008 * math.sin((zt - 0.965) / 0.28 * math.pi))
                yf = _torso_front_y('B', zt, xt) - 0.0075
                pts.append((xt, yf, zt)); radii.append(0.0060)
            tb(pts, radii, 'MAT_B_VestTrim', tw, sides=6)
        # vest hem trim
        v, f = torus((0, 0.003 * S, 0.953 * S), 0.149 * S, 0.010 * S, axis=(0, 0, 1), segs=26, sides=7, R2=0.105 * S)
        BD.add(v, f, 'MAT_B_VestTrim', tw)
        # brass buttons down vest front
        for zt in (1.02, 1.085, 1.15, 1.215):
            xt = 0.030
            yf = -(_torso_front_y('B', zt, xt)) * 1.0 + 0.003
            # front y is negative; button sits slightly proud toward camera
            el((xt, _torso_front_y('B', zt, xt) - 0.0085, zt), (0.0095, 0.006, 0.0095), 'MAT_Brass', tw, segs=10, rings=6)
        # small vest side pocket flaps
        for side in (1, -1):
            el((side * 0.118, -0.098, 1.035), (0.036, 0.012, 0.018), 'MAT_B_VestTrim', tw, R=rot_z(side * 0.55) @ rot_y(side * 0.12))
        # ---- LEFT-CHEST POCKET (B's left = +X) ----
        pc = POCKET_CENTER_T * S
        Rp = rot_z(POCKET_PHI_T)
        v, f = box(pc, tuple(q * S for q in POCKET_SIZE_T), R=Rp)
        BD.add(v, f, 'MAT_B_Pocket', {'spine_03': 1.0}, smooth=False)
        # raised pocket lip along top edge, rotated with panel
        lip_c = POCKET_CENTER_T + Vector((0.0, -0.006, POCKET_SIZE_T[2] / 2 - 0.006))
        # shift along rotated local x/y: local offsets
        loc_off = Vector((0.0, -0.0045, 0.039))
        lip_world_t = POCKET_CENTER_T + Rp @ loc_off
        v, f = box(tuple(q * S for q in lip_world_t), (0.083 * S, 0.015 * S, 0.014 * S), R=Rp)
        BD.add(v, f, 'MAT_B_VestTrim', {'spine_03': 1.0}, smooth=False)
        # teal embroidery band across pocket panel (decorative stripe)
        stripe_t = POCKET_CENTER_T + Rp @ Vector((0.0, -0.0058, 0.010))
        v, f = box(tuple(q * S for q in stripe_t), (0.074 * S, 0.0025 * S, 0.008 * S), R=Rp)
        BD.add(v, f, 'MAT_B_HairTie', {'spine_03': 1.0}, smooth=False)
        btn_t = POCKET_CENTER_T + Rp @ Vector((0.0, -0.009, 0.033))
        v, f = ellipsoid(btn_t * S, (0.0065 * S, 0.004 * S, 0.0065 * S), segs=9, rings=5)
        BD.add(v, f, 'MAT_Brass', {'spine_03': 1.0})
        # teal shirt hem visible below vest
        v, f = torus((0, 0.002 * S, 0.905 * S), 0.148 * S, 0.014 * S, axis=(0, 0, 1), segs=24, sides=7, R2=0.104 * S)
        BD.add(v, f, 'MAT_B_Teal', tw)
    # ---------------- scarf A ----------------
    if char == 'A':
        v, f = torus((-0.002 * S, -0.008 * S, 1.326 * S), 0.078 * S, 0.027 * S, axis=(0, 0.10, 1), segs=26, sides=9, R2=0.066 * S)
        BD.add(v, f, 'MAT_A_Scarf', {'spine_03': 0.6, 'neck': 0.4})
        tail_pts = [(-0.040, -0.070, 1.318), (-0.060, -0.110, 1.292), (-0.078, -0.132, 1.245), (-0.083, -0.139, 1.190),
                    (-0.074, -0.140, 1.135), (-0.062, -0.136, 1.090), (-0.055, -0.131, 1.066)]
        tail_r = [0.022, 0.028, 0.030, 0.031, 0.030, 0.027, 0.020]
        pts = [Vector(p) * S for p in tail_pts]; rr = [q * S for q in tail_r]
        v, f = tube(pts, rr, sides=10, round_ends=True, ry_scale=0.62)
        def scarf_w(vv):
            zt = vv.z / S
            w2 = 1.0 - smoothstep((zt - 1.10) / 0.10)
            return {'scarf_01': 1 - w2, 'scarf_02': w2}
        BD.add(v, f, 'MAT_A_Scarf', scarf_w)
        # scarf knot
        el((-0.037, -0.075, 1.318), (0.032, 0.028, 0.028), 'MAT_A_Scarf', {'spine_03': 0.5, 'neck': 0.5})
        # fringe at tail end
        for k in range(4):
            x = -0.075 + k * 0.013
            tb([(x, -0.132, 1.070), (x - 0.003, -0.128, 1.045), (x - 0.002, -0.125, 1.028)], [0.0055, 0.0045, 0.0022], 'MAT_A_Scarf',
               {'scarf_02': 1.0}, sides=5)
    # ---------------- pelvis / pants top ----------------
    el((0, 0.006, 0.915), (0.148, 0.102, 0.083), 'MAT_%s_Pants' % char, {'pelvis': 1.0}, segs=22, rings=9)
    # ---------------- arms ----------------
    for sfx, side in (('L', 1), ('R', -1)):
        ar = spec['arms'][sfx]
        sh, elb, wr = ar['shoulder'], ar['elbow'], ar['wrist']
        upper_mat = 'MAT_A_Rust' if char == 'A' else 'MAT_B_Teal'
        cuff_mat = 'MAT_A_RustDark' if char == 'A' else 'MAT_B_Indigo'
        r_sh = (0.061 if char == 'A' else 0.052) * S
        r_el_u = (0.050 if char == 'A' else 0.042) * S
        # shoulder ball
        v, f = ellipsoid(sh, (r_sh * 1.04, r_sh * 1.0, r_sh * 1.03), segs=14, rings=9)
        BD.add(v, f, upper_mat, {'upper_arm.' + sfx: 0.72, 'clavicle.' + sfx: 0.28})
        # upper sleeve
        v, f = rounded_tube(sh, elb, r_sh, r_el_u, sides=14, n=5)
        # rounded_tube scales nothing; sh/elb already scaled, radii scaled
        BD.add(v, f, upper_mat, {'upper_arm.' + sfx: 1.0})
        axis = (elb - sh).normalized()
        cuff_c = elb - axis * (0.050 * S)
        v, f = torus(cuff_c, r_el_u * 1.06, 0.0155 * S, axis=axis, segs=18, sides=8)
        BD.add(v, f, cuff_mat, {'upper_arm.' + sfx: 0.75, 'forearm.' + sfx: 0.25})
        # forearm bare skin
        r_el_f = (0.047 if char == 'A' else 0.039) * S
        r_wr = (0.034 if char == 'A' else 0.029) * S
        v, f = rounded_tube(elb, wr, r_el_f, r_wr, sides=14, n=5)
        BD.add(v, f, skin, {'forearm.' + sfx: 1.0})
        # elbow round + forearm muscle bulge
        v, f = ellipsoid(elb, (r_el_f * 1.04, r_el_f * 1.04, r_el_f * 1.04), segs=12, rings=8)
        BD.add(v, f, skin, {'forearm.' + sfx: 0.7, 'upper_arm.' + sfx: 0.3})
        fc = elb + (wr - elb) * 0.28
        v, f = ellipsoid(fc, (r_el_f * 1.02, r_el_f * 1.12, (wr - elb).length * 0.30), segs=12, rings=8, R=axes_matrix(Vector((1, 0, 0)), Vector((0, 1, 0)), (wr - elb).normalized()))
        BD.add(v, f, skin, {'forearm.' + sfx: 1.0})
        if char == 'A' and sfx == 'R':
            fa = (wr - elb).normalized(); Lf = (wr - elb).length
            p1 = elb + fa * (Lf * 0.34); p2 = elb + fa * (Lf * 0.935)
            v, f = rounded_tube(p1, p2, 0.0470 * S, 0.0400 * S, sides=14, n=5)
            BD.add(v, f, 'MAT_A_Bracer', {'forearm.R': 1.0})
            for t in (0.37, 0.60, 0.84, 0.92):
                c = elb + fa * (Lf * t); rr = (0.0470 + (0.0400 - 0.0470) * ((t - 0.34) / 0.595)) * S + 0.002 * S
                v, f = torus(c, rr, 0.0045 * S, axis=fa, segs=16, sides=6)
                BD.add(v, f, 'MAT_A_BracerTrim', {'forearm.R': 1.0})
            # stitched leather detail: thin plate on outer forearm (+X side for right arm? right forearm at -X, outer = -X)
            outn = Vector((-1, 0, 0)); outn = (outn - fa * fa.dot(outn)).normalized()
            c = elb + fa * (Lf * 0.64) + outn * (0.044 * S)
            v, f = ellipsoid(c, (0.006 * S, 0.022 * S, 0.040 * S), segs=10, rings=7, R=rot_y(side * 0.0))
            BD.add(v, f, 'MAT_A_BracerTrim', {'forearm.R': 1.0})
    # ---------------- legs / boots ----------------
    # rework2: full standing clay figures, real weighted legs/boots/soles for ground contact.
    for sfx, side in (('L', 1), ('R', -1)):
        lg = spec['legs'][sfx]
        hip, knee, ankle = Vector((side * 0.094, 0.004, 0.885)), Vector((side * 0.105, -0.060, 0.500)), Vector((side * 0.100, 0.005, 0.105))
        sl = 1.0 if char == 'A' else 0.90
        mid1 = hip.lerp(knee, 0.45) + Vector((-side * 0.004, -0.006, 0))
        calf = knee.lerp(ankle, 0.52) + Vector((0, 0.020, 0))
        pts = [hip, mid1, knee, calf, Vector((side * 0.100, 0.006, 0.118))]
        rr = [0.090 * sl, 0.084 * sl, 0.070 * sl, 0.064 * sl, 0.048 * sl]
        v, f = tube([(p.x) * S for p in pts] and [p * S for p in pts], [q * S for q in rr], sides=14, round_ends=True)
        def leg_w(vv):
            zt = vv.z / S
            ws = smoothstep((0.485 - zt) / 0.085)
            return {'thigh.' + sfx: 1 - ws, 'shin.' + sfx: ws}
        BD.add(v, f, 'MAT_%s_Pants' % char, leg_w)
        # cargo pocket on outer thigh
        pc = hip.lerp(knee, 0.52) + Vector((side * (0.080 * sl) * 1.0, -0.010, 0.0))
        v, f = ellipsoid(pc, (0.020 * S, 0.052 * S, 0.058 * S), segs=12, rings=8)
        BD.add(v, f, 'MAT_%s_Pants' % char, {'thigh.' + sfx: 1.0})
        # knee pad seam (slightly darker)
        v, f = ellipsoid(knee + Vector((0, -0.048, 0.01)), (0.045 * sl * S, 0.020 * S, 0.050 * S), segs=12, rings=7)
        BD.add(v, f, 'MAT_%s_Pants' % char, {'thigh.' + sfx: 0.5, 'shin.' + sfx: 0.5})
        # boot shaft
        sh_pts = [Vector((side * 0.100, 0.005, 0.118)), Vector((side * 0.100, 0.006, 0.18)), Vector((side * 0.100, 0.006, 0.252))]
        v, f = tube([p * S for p in sh_pts], [0.053 * S, 0.057 * S, 0.062 * S], sides=14, round_ends=True)
        BD.add(v, f, 'MAT_%s_Boots' % char, {'shin.' + sfx: 1.0})
        v, f = torus(Vector((side * 0.100, 0.006, 0.246)) * S, 0.060 * S, 0.011 * S, axis=(0, 0, 1), segs=18, sides=7)
        BD.add(v, f, 'MAT_%s_Boots' % char, {'shin.' + sfx: 1.0})
        # boot upper foot
        def foot_w(vv):
            yt = vv.y / S
            wt = smoothstep((-yt - 0.090) / 0.080)
            return {'toe.' + sfx: wt, 'foot.' + sfx: 1.0 - wt}
        v, f = ellipsoid(Vector((side * 0.100, -0.050, 0.070)) * S, (0.052 * S, 0.140 * S, 0.052 * S), segs=16, rings=9)
        BD.add(v, f, 'MAT_%s_Boots' % char, foot_w)
        # toe cap slight ridge
        v, f = ellipsoid(Vector((side * 0.100, -0.146, 0.062)) * S, (0.047 * S, 0.048 * S, 0.036 * S), segs=12, rings=7)
        BD.add(v, f, 'MAT_%s_Boots' % char, {'toe.' + sfx: 0.8, 'foot.' + sfx: 0.2})
        # sole (bottom exactly at ground z=0)
        v, f = ellipsoid(Vector((side * 0.100, -0.050, 0.018)) * S, (0.055 * S, 0.146 * S, 0.018 * S), segs=18, rings=7)
        BD.add(v, f, 'MAT_Sole', foot_w)
        # heel block for grounded silhouette
        v, f = rounded_tube(Vector((side * 0.100, 0.058, 0.0)) * S, Vector((side * 0.100, 0.058, 0.040)) * S, 0.026 * S, 0.030 * S, sides=10, n=2)
        BD.add(v, f, 'MAT_Sole', {'foot.' + sfx: 1.0})
        # boot laces/strap
        v, f = torus(Vector((side * 0.100, -0.020, 0.106)) * S, 0.050 * S, 0.007 * S, axis=(0, 0.35, 1), segs=16, sides=6)
        BD.add(v, f, 'MAT_A_Bracer' if char == 'A' else 'MAT_Sole', {'foot.' + sfx: 0.5, 'shin.' + sfx: 0.5})
    # ---------------- neck ----------------
    tb([(0, 0.006, 1.288), (0, 0.002, 1.34), (0, -0.004, 1.41)], [0.053, 0.050, 0.047], skin, {'neck': 0.75, 'spine_03': 0.25}, sides=16)
    # ---------------- head & face ----------------
    Hw = {'head': 1.0}; Jw = {'jaw': 1.0}
    if char == 'A':
        el((0, 0.004, 1.548), (0.093, 0.103, 0.118), skin, Hw, segs=22, rings=14)
        el((0, -0.078, 1.470), (0.052, 0.042, 0.034), skin, Jw, segs=16, rings=9)
        for side in (1, -1):
            el((side * 0.058, -0.040, 1.492), (0.030, 0.040, 0.032), skin, {'head': 0.5, 'jaw': 0.5}, segs=14, rings=8)
            el((side * 0.060, -0.074, 1.523), (0.030, 0.025, 0.022), skin, Hw, segs=14, rings=8)
        # forehead
        el((0, -0.070, 1.598), (0.074, 0.036, 0.040), skin, Hw, segs=18, rings=9)
    else:
        el((0, 0.004, 1.546), (0.090, 0.100, 0.114), skin, Hw, segs=22, rings=14)
        el((0, -0.070, 1.471), (0.047, 0.039, 0.032), skin, Jw, segs=16, rings=9)
        for side in (1, -1):
            el((side * 0.054, -0.042, 1.494), (0.028, 0.036, 0.030), skin, {'head': 0.5, 'jaw': 0.5}, segs=14, rings=8)
            el((side * 0.052, -0.078, 1.519), (0.028, 0.024, 0.025), skin, Hw, segs=14, rings=8)
        el((0, -0.070, 1.593), (0.072, 0.036, 0.040), skin, Hw, segs=18, rings=9)
    # nose
    ns = 1.06 if char == 'A' else 0.94
    el((0, -0.094, 1.536), (0.0155 * ns, 0.026, 0.032 * ns), skin, Hw, segs=12, rings=9)
    el((0, -0.113, 1.514), (0.0205 * ns, 0.021, 0.017 * ns), skin, Hw, segs=14, rings=8)
    for side in (1, -1):
        el((side * 0.014, -0.106, 1.508), (0.011 * ns, 0.012, 0.009), skin, Hw, segs=10, rings=6)
        # ears
        el((side * 0.093, 0.004, 1.540), (0.016, 0.026, 0.034), skin, Hw, segs=12, rings=8)
        el((side * 0.097, -0.008, 1.538), (0.008, 0.013, 0.021), skin_sh, Hw, segs=10, rings=6)
    # eyes
    if char == 'A':
        ex, ez, erx, ery, erz = 0.041, 1.554, 0.0205, 0.013, 0.0145
        irx, irz, prx, prz, gl = 0.0105, 0.0108, 0.0053, 0.0058, 0.0028
        mat_iris = 'MAT_IrisA'
        lid_up_c = (0.041, -0.090, 1.570); lid_up_r = (0.0225, 0.010, 0.0090)
        lid_lo_c = (0.041, -0.090, 1.5425); lid_lo_r = (0.0205, 0.009, 0.0060)
    else:
        ex, ez, erx, ery, erz = 0.040, 1.551, 0.0240, 0.013, 0.0175
        irx, irz, prx, prz, gl = 0.0138, 0.0146, 0.0072, 0.0078, 0.0034
        mat_iris = 'MAT_IrisB'
        lid_up_c = (0.040, -0.089, 1.570); lid_up_r = (0.026, 0.010, 0.0105)
        lid_lo_c = (0.040, -0.089, 1.5395); lid_lo_r = (0.0235, 0.009, 0.0062)
    for side, sfx in ((1, 'L'), (-1, 'R')):
        el((side * ex, -0.085, ez), (erx, ery, erz), 'MAT_EyeWhite', Hw, segs=18, rings=10)
        el((side * ex, -0.0968, ez), (irx, 0.0042, irz), mat_iris, {'eye_look': 1.0}, segs=14, rings=8)
        el((side * ex, -0.0998, ez), (prx, 0.0028, prz), 'MAT_Pupil', {'eye_look': 1.0}, segs=12, rings=6)
        el((side * ex + 0.0036, -0.1018, ez + 0.0040), (gl, 0.0016, gl), 'MAT_EyeGlint', {'eye_look': 1.0}, segs=8, rings=5)
        # upper lid skin fold + lower lid
        el((side * lid_up_c[0], lid_up_c[1], lid_up_c[2]), lid_up_r, skin, {'upper_lid.' + sfx: 1.0}, segs=16, rings=8)
        el((side * lid_lo_c[0], lid_lo_c[1], lid_lo_c[2]), lid_lo_r, skin, {'lower_lid.' + sfx: 1.0}, segs=14, rings=7)
        # lash line (dark thin) attached to upper lid for expression
        el((side * ex, -0.0975, lid_up_c[2] - 0.0058), (erx * 0.98, 0.003, 0.0022), 'MAT_B_Hair' if char == 'B' else 'MAT_A_Brow', {'upper_lid.' + sfx: 1.0}, segs=12, rings=5)
        # brows
        if char == 'A':
            el((side * 0.045, -0.102, 1.5855), (0.032, 0.0085, 0.0080), 'MAT_A_Brow', {'brow.' + sfx: 1.0}, segs=14, rings=8, R=rot_y(side * 0.10))
        else:
            el((side * 0.043, -0.1005, 1.5855), (0.0315, 0.0095, 0.0098), 'MAT_B_Brow', {'brow.' + sfx: 1.0}, segs=14, rings=8, R=rot_y(side * 0.12))
    # mouth
    el((0, -0.100, 1.4915), (0.0265, 0.010, 0.0058), lip, {'head': 0.75, 'smile.L': 0.125, 'smile.R': 0.125}, segs=14, rings=7)
    el((0, -0.098, 1.4815), (0.0235, 0.011, 0.0072), lip, {'jaw': 0.35, 'head': 0.40, 'smile.L': 0.125, 'smile.R': 0.125}, segs=14, rings=7)
    el((0, -0.1055, 1.4865), (0.0225, 0.0045, 0.0026), 'MAT_MouthDark', {'mouth_frown': 0.65, 'head': 0.35}, segs=14, rings=5)
    for side, sfx in ((1, 'L'), (-1, 'R')):
        el((side * 0.0245, -0.103, 1.4865), (0.0080, 0.0045, 0.0034), 'MAT_MouthDark', {'smile.' + sfx: 0.8, 'mouth_frown': 0.2}, segs=10, rings=5)
    # age lines / beard / hair
    if char == 'A':
        for side in (1, -1):
            # crow's feet
            tb([(side * 0.062, -0.089, ez + 0.001), (side * 0.071, -0.082, ez + 0.006), (side * 0.079, -0.074, ez + 0.008)], [0.0018, 0.0016, 0.0008], skin_sh, Hw, sides=5)
            tb([(side * 0.062, -0.089, ez - 0.002), (side * 0.072, -0.082, ez - 0.006), (side * 0.080, -0.074, ez - 0.009)], [0.0018, 0.0015, 0.0008], skin_sh, Hw, sides=5)
            # nasolabial folds
            tb([(side * 0.022, -0.104, 1.512), (side * 0.030, -0.099, 1.500), (side * 0.038, -0.091, 1.487), (side * 0.040, -0.086, 1.476)],
               [0.0022, 0.0024, 0.0020, 0.0009], skin_sh, Hw, sides=5)
        # forehead lines
        for k, zz in enumerate((1.604, 1.615, 1.625)):
            tb([(-0.042, -0.088 - 0.004 * k * 0, zz), (-0.020, -0.094, zz + 0.002), (0.0, -0.096, zz + 0.003), (0.022, -0.094, zz + 0.002), (0.042, -0.088, zz)],
               [0.0011, 0.0016, 0.0018, 0.0016, 0.0011], skin_sh, Hw, sides=5)
        # grey trimmed beard
        el((0, -0.079, 1.458), (0.053, 0.039, 0.028), 'MAT_A_Beard', Jw, segs=18, rings=9)
        el((0, -0.095, 1.469), (0.034, 0.024, 0.020), 'MAT_A_Beard', Jw, segs=14, rings=8)
        for side, sfx in ((1, 'L'), (-1, 'R')):
            el((side * 0.058, -0.052, 1.489), (0.026, 0.032, 0.036), 'MAT_A_Beard', {'jaw': 0.4, 'head': 0.6}, segs=14, rings=8)
            el((side * 0.016, -0.106, 1.4995), (0.021, 0.008, 0.0065), 'MAT_A_Beard', Hw, segs=12, rings=6, R=rot_y(side * 0.12))
        # hair swept back
        el((0, 0.020, 1.597), (0.099, 0.107, 0.083), 'MAT_A_Hair', Hw, segs=22, rings=12)
        el((0, 0.090, 1.558), (0.078, 0.042, 0.064), 'MAT_A_HairShade', Hw, segs=18, rings=10)
        for i, xx in enumerate((-0.072, -0.036, 0.0, 0.036, 0.072)):
            pts = [(xx * 0.85, -0.066, 1.636 + 0.010 * (1 - abs(xx) / 0.072)), (xx * 1.04, -0.020, 1.671 + 0.006 * math.cos(i)),
                   (xx * 1.02, 0.035, 1.674), (xx * 0.90, 0.085, 1.642), (xx * 0.72, 0.118, 1.596)]
            tb(pts, [0.008, 0.014, 0.014, 0.011, 0.006], 'MAT_A_Hair' if i % 2 == 0 else 'MAT_A_HairShade', Hw, sides=7)
        for side in (1, -1):
            el((side * 0.088, -0.022, 1.580), (0.016, 0.026, 0.040), 'MAT_A_HairShade', Hw, segs=12, rings=8)
    else:
        # B: soft rounded features, faint smile lines
        for side in (1, -1):
            tb([(side * 0.064, -0.086, ez + 0.001), (side * 0.072, -0.080, ez + 0.007)], [0.0012, 0.0006], skin_sh, Hw, sides=5)
        # black hair cap
        el((0, 0.014, 1.595), (0.103, 0.108, 0.088), 'MAT_B_Hair', Hw, segs=22, rings=12)
        el((0, 0.080, 1.565), (0.086, 0.054, 0.072), 'MAT_B_Hair', Hw, segs=20, rings=10)
        # side-swept fringe lobes
        for i, (xx, yy, zz, rx, rz, ang) in enumerate([(-0.066, -0.074, 1.622, 0.036, 0.024, 0.45), (-0.032, -0.083, 1.633, 0.036, 0.026, 0.22),
                                                     (0.004, -0.086, 1.637, 0.034, 0.027, -0.05), (0.040, -0.083, 1.631, 0.036, 0.026, -0.30),
                                                     (0.070, -0.073, 1.617, 0.032, 0.024, -0.52)]):
            el((xx, yy, zz), (rx, 0.024, rz), 'MAT_B_Hair' if i % 2 == 0 else 'MAT_B_HairHi', Hw, segs=14, rings=8, R=rot_y(ang))
        # low bun + teal cloth tie + short braid tail
        el((0, 0.126, 1.518), (0.058, 0.052, 0.056), 'MAT_B_Hair', Hw, segs=18, rings=10)
        el((0, 0.112, 1.512), (0.070, 0.036, 0.038), 'MAT_B_HairHi', Hw, segs=16, rings=8)
        v, f = torus((0, 0.088 * S, 1.510 * S), 0.056 * S, 0.010 * S, axis=(0, 1, 0.15), segs=22, sides=8, R2=0.040 * S)
        BD.add(v, f, 'MAT_B_HairTie', Hw)
        # small bow loops of teal tie
        for side in (1, -1):
            el((side * 0.036, 0.070, 1.542), (0.022, 0.012, 0.016), 'MAT_B_HairTie', Hw, segs=10, rings=6, R=rot_y(side * 0.5))
        braid = [(-0.004, 0.143, 1.482), (-0.012, 0.148, 1.452), (-0.004, 0.144, 1.425), (-0.010, 0.138, 1.398), (-0.006, 0.132, 1.372)]
        tb(braid, [0.028, 0.027, 0.023, 0.017, 0.008], 'MAT_B_Hair', Hw, sides=9)
        el((-0.006, 0.130, 1.367), (0.014, 0.014, 0.017), 'MAT_B_HairTie', Hw, segs=10, rings=6)
        # loose strands by ears
        for side in (1, -1):
            tb([(side * 0.086, -0.036, 1.606), (side * 0.095, -0.048, 1.574), (side * 0.097, -0.052, 1.540), (side * 0.093, -0.046, 1.508), (side * 0.088, -0.040, 1.493)],
               [0.0065, 0.0060, 0.0052, 0.0038, 0.0016], 'MAT_B_Hair', Hw, sides=6)
            tb([(side * 0.094, -0.012, 1.584), (side * 0.100, -0.018, 1.545), (side * 0.098, -0.016, 1.512)], [0.0055, 0.0045, 0.0015], 'MAT_B_Hair', Hw, sides=6)

def _add_hand(HD, char, spec, sfx):
    hr = spec['hands'][sfx]
    skin = 'MAT_%s_Skin' % char
    wrist = hr['wrist']; d = hr['d']; n = hr['n']; w = hr['w']; hs = hr['hs']
    hand_bone = 'hand.' + sfx
    Rm = axes_matrix(d, n, w)
    v, f = ellipsoid(wrist + d * (0.046 * hs), (0.046 * hs, 0.0138 * hs, 0.041 * hs), segs=18, rings=10, R=Rm)
    HD.add(v, f, skin, {hand_bone: 1.0})
    # thenar pad
    v, f = ellipsoid(wrist + d * (0.030 * hs) + w * (0.026 * hs) - n * (0.006 * hs), (0.021 * hs, 0.013 * hs, 0.020 * hs), segs=12, rings=8, R=Rm)
    HD.add(v, f, skin, {hand_bone: 1.0})
    # wrist ball blending forearm and hand
    v, f = ellipsoid(wrist, (0.031 * hs, 0.032 * hs, 0.031 * hs), segs=14, rings=9)
    HD.add(v, f, skin, {hand_bone: 0.55, 'forearm.' + sfx: 0.45})
    # fingers
    for fn in FINGER_NAMES:
        fd = spec['fingers'][sfx][fn]
        J = fd['joints']; radii = fd['radii']; bones = fd['bones']
        v, f = tube(J, radii, sides=10, round_ends=True)
        k = fd['dir'].normalized()
        cum = [(0, 0)]
        for i in range(3):
            cum.append((i + 1, cum[-1][1] + (J[i + 1] - J[i]).length))
        total = cum[3][1]
        bw = 0.0065 * hr['hs'] * 8.0 / 8.0
        def fw(vv, J=J, k=k, cum=cum, bones=bones, bw=bw):
            pos = (vv - J[0]).dot(k)
            c1, c2 = cum[1][1], cum[2][1]
            b1 = smoothstep((pos - (c1 - bw)) / (2 * bw))
            b2 = smoothstep((pos - (c2 - bw)) / (2 * bw))
            w1 = 1.0 - b1
            w2 = b1 * (1.0 - b2)
            w3 = b1 * b2
            return {bones[0]: w1, bones[1]: w2, bones[2]: w3}
        HD.add(v, f, skin, fw)
        # knuckle creases (subtle darker rings at joints)
        for j in (1, 2):
            c = J[j]
            ax = (J[j + 1] - J[j]).normalized()
            v, f = torus(c, fd['radii'][j] * 1.005, 0.0011 * hr['hs'], axis=ax, segs=10, sides=4)
            HD.add(v, f, 'MAT_%s_SkinShade' % char, {bones[j - 1]: 0.5, bones[j]: 0.5})
    # fingernails on index..pinky tips (skin light/pale) for readability
    nail_mat = 'MAT_EyeWhite' if False else skin
    return

def build_character(char, coll):
    S = 1.0 if char == 'A' else 0.915
    shoulder_x = 0.190 if char == 'A' else 0.168
    spec = skel_spec(S, shoulder_x)
    arm = build_armature('CHR_%s_Rig' % char, spec, coll)
    BD = Builder('CHR_%s_Body' % char)
    _add_body(BD, char, spec, S)
    body = BD.finish(coll, arm_obj=arm)
    hands = {}
    for sfx in ('L', 'R'):
        HD = Builder('CHR_%s_Hand%s' % (char, sfx))
        _add_hand(HD, char, spec, sfx)
        hands[sfx] = HD.finish(coll, arm_obj=arm)
    rig = Rig(arm, spec, char)
    return {'rig': rig, 'arm': arm, 'body': body, 'hands': hands, 'spec': spec, 'char': char, 'S': S}
