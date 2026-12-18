"""EMBER Gate1: 720-frame keyframe animation bake for rigs, props, FX, lights, cameras.
All targets here are world-space contact points (true pads / palm surfaces); the rig solves to them."""
import bpy, math
from mathutils import Vector, Matrix, Quaternion
from ember_lib import *
from ember_set import torch_radius, JAR_H, jar_radius, jar_point, jar_normal_out, TORCH_HEAD_S, BRUSH_LEN
from ember_rig import FINGER_NAMES, WRIST_FRAC
from ember_chars import POCKET_ROOT_T, POCKET_AXIS_T, POCKET_BONE

NF = 720
PI = math.pi

def tr(keys, f, smooth=True):
    # accept compact flat tuple tracks, e.g. (frame, a, b) meaning (frame, (a, b))
    if len(keys[0]) > 2:
        keys = [(k[0], tuple(k[1:])) for k in keys]
    if f <= keys[0][0]:
        v = keys[0][1]; return v if isinstance(v, (int, float)) else Vector(v)
    if f >= keys[-1][0]:
        v = keys[-1][1]; return v if isinstance(v, (int, float)) else Vector(v)
    for i in range(len(keys) - 1):
        f0, v0 = keys[i]; f1, v1 = keys[i + 1]
        if f <= f1:
            t = (f - f0) / (f1 - f0)
            if smooth: t = smoothstep(t)
            if isinstance(v0, (int, float)): return v0 + (v1 - v0) * t
            return Vector(v0).lerp(Vector(v1), t)
    return Vector(keys[-1][1])

def bump(f, c, half):
    d = abs(f - c) / half
    if d >= 1.0: return 0.0
    return math.cos(d * PI * 0.5) ** 2

# ---------------------------------------------------------------------------
# World staging & trajectories
# ---------------------------------------------------------------------------
BASE_A = Vector((-0.20, 0.405, 0.0)); YAW_A = 24.0  # moved 3.5cm toward plinth for reach; feet stay planted in rig
BASE_B = Vector((0.16, 0.347, 0.0)); YAW_B = -33.0  # moved 3.8cm toward plinth for reach

JAR_REST = Vector((0.0, -0.12, 0.72))
JAR_LOC = [(1, JAR_REST), (589, JAR_REST), (590, (0.0, -0.1198, 0.7206)), (596, (0.0, -0.116, 0.737)), (605, (0.0, -0.108, 0.775)),
           (612, (0.0, -0.096, 0.824)), (618, (0.0, -0.085, 0.870)), (625, (0.003, -0.075, 0.881)), (631, (0.020, -0.064, 0.886)),
           (640, (0.020, -0.069, 0.884)), (650, (0.027, -0.046, 0.891)), (662, (0.042, -0.012, 0.900)), (676, (0.046, 0.002, 0.905)),
           (690, (0.050, 0.006, 0.907)), (720, (0.050, 0.008, 0.908))]

def jar_loc(f):
    return tr(JAR_LOC, f)

TORCH_REST_AXIS = Vector((-0.921, -0.386, 0.047)).normalized()
TORCH_REST_BUTT = Vector((-0.098, -0.142, 0.742))
TORCH_KEYS = [(1, (-0.30, 0.13, 1.56), (0.06, 0.16, 1.0)), (30, (-0.31, 0.12, 1.57), (0.05, 0.14, 1.0)),
              (45, (-0.25, 0.115, 1.585), (0.10, 0.15, 0.985)), (56, (-0.16, 0.105, 1.62), (0.18, 0.16, 0.97)),
              (68, (-0.07, 0.115, 1.65), (0.25, 0.18, 0.945)), (78, (-0.045, 0.12, 1.66), (0.28, 0.20, 0.935)),
              (88, (-0.08, 0.11, 1.615), (0.16, 0.15, 0.975)), (100, (-0.12, 0.075, 1.56), (0.06, 0.10, 1.0)),
              (125, (-0.14, 0.045, 1.485), (-0.03, 0.07, 1.0)), (150, (-0.135, 0.015, 1.455), (-0.05, 0.04, 1.0)),
              (170, (-0.14, 0.012, 1.445), (-0.03, 0.04, 1.0)), (180, (-0.145, 0.010, 1.445), (0.0, 0.04, 1.0)),
              (181, (-0.145, 0.0, 1.455), (0.02, 0.02, 1.0)), (200, (-0.145, -0.01, 1.462), (0.02, 0.0, 1.0)),
              (210, (-0.14, -0.018, 1.468), (0.02, 0.0, 1.0)), (222, (-0.135, -0.025, 1.47), (-0.10, 0.015, 0.995)),
              (232, (-0.14, -0.03, 1.468), (-0.20, 0.02, 0.975)), (245, (-0.15, -0.035, 1.455), (-0.23, 0.03, 0.95)),
              (258, (-0.15, -0.02, 1.43), (-0.12, 0.015, 0.98)), (272, (-0.15, -0.005, 1.40), (-0.05, 0.005, 0.995)),
              (286, (-0.15, 0.0, 1.378), (-0.02, 0.0, 1.0)), (298, (-0.155, 0.0, 1.365), (0.0, 0.0, 1.0)),
              (315, (-0.16, 0.0, 1.362), (0.0, 0.0, 1.0)), (360, (-0.168, 0.0, 1.358), (-0.02, 0.0, 1.0)),
              (365, (-0.185, -0.015, 1.315), (-0.16, -0.06, 0.98)), (372, (-0.26, -0.06, 1.16), (-0.45, -0.20, 0.55)),
              (380, (-0.38, -0.19, 1.00), (-0.72, -0.30, 0.30)), (386, (-0.465, -0.27, 0.85), (-0.87, -0.36, 0.12)),
              (390, (-0.497, -0.305, 0.777), (-0.915, -0.383, 0.05)), (392, TORCH_REST_BUTT + TORCH_REST_AXIS * TORCH_HEAD_S, TORCH_REST_AXIS)]
TORCH_KEYS = [(f, Vector(H), Vector(T).normalized()) for f, H, T in TORCH_KEYS]

def torch_state(f):
    if f >= 392:
        T = TORCH_REST_AXIS.copy(); return TORCH_REST_BUTT.copy(), T
    for i in range(len(TORCH_KEYS) - 1):
        f0, h0, t0 = TORCH_KEYS[i]; f1, h1, t1 = TORCH_KEYS[i + 1]
        if f <= f1:
            s = (f - f0) / (f1 - f0)
            # gentle smoothing at macro level
            ss = smoothstep(s)
            H = h0.lerp(h1, ss); T = t0.lerp(t1, ss).normalized()
            return H - T * TORCH_HEAD_S, T
    return TORCH_REST_BUTT.copy(), TORCH_REST_AXIS.copy()

# ---------------------------------------------------------------------------
# Hand contact frame helpers
# ---------------------------------------------------------------------------
def rframe(p, d, n):
    d = Vector(d).normalized(); n = Vector(n); n = (n - d * d.dot(n)).normalized()
    return (Vector(p), d, n)

def lerp_frame(a, b, s):
    if s <= 0.0: return (a[0].copy(), a[1].copy(), a[2].copy())
    if s >= 1.0: return (b[0].copy(), b[1].copy(), b[2].copy())
    p = a[0].lerp(b[0], s)
    d = a[1].lerp(b[1], s)
    if d.length < 1e-5: d = a[1].copy()
    d.normalize()
    n = a[2].lerp(b[2], s)
    n = n - d * d.dot(n)
    if n.length < 1e-5: n = a[1].copy()
    n.normalize()
    return (p, d, n)

def path_frames(keys, f):
    if f <= keys[0][0]: return keys[0][1]
    if f >= keys[-1][0]: return keys[-1][1]
    for i in range(len(keys) - 1):
        f0, a = keys[i]; f1, b = keys[i + 1]
        if f <= f1:
            return lerp_frame(a, b, smoothstep((f - f0) / (f1 - f0)))
    return keys[-1][1]

def grip_frame_right(G, T, h0, s, r, hs, eps=0.0008):
    G = Vector(G); T = Vector(T).normalized(); w = T * s
    d = h0 - w * h0.dot(w)
    if d.length < 1e-4: d = Vector((1, 0, 0)) - w * w.x
    d.normalize()
    n = w.cross(d).normalized()
    C = G - n * (r + WRIST_FRAC * hs + eps)
    return (C, d, n)

CURL_DEF = {
 'relax': {'index': (12, 16, 10), 'middle': (14, 18, 12), 'ring': (16, 20, 12), 'pinky': (18, 22, 14), 'thumb': (8, 10, 8)},
 'soft': {'index': (16, 22, 16), 'middle': (18, 24, 16), 'ring': (22, 26, 18), 'pinky': (24, 28, 18), 'thumb': (10, 12, 8)},
 'torch': {'index': (55, 65, 40), 'middle': (60, 70, 42), 'ring': (62, 72, 44), 'pinky': (64, 70, 44), 'thumb': (28, 32, 20)},
 'brush': {'index': (46, 56, 34), 'middle': (50, 58, 36), 'ring': (52, 60, 38), 'pinky': (55, 60, 38), 'thumb': (22, 28, 18)},
 'palming': {'index': (16, 22, 16), 'middle': (18, 24, 18), 'ring': (22, 26, 18), 'pinky': (24, 28, 20), 'thumb': (10, 12, 8)},
 'probing': {'index': (26, 32, 20), 'middle': (22, 28, 18), 'ring': (18, 22, 14), 'pinky': (12, 16, 12), 'thumb': (8, 10, 8)},
 'cup': {'index': (48, 58, 32), 'middle': (50, 60, 34), 'ring': (52, 60, 36), 'pinky': (54, 62, 36), 'thumb': (24, 30, 20)},
 'shoulder_grip': {'index': (38, 46, 28), 'middle': (42, 50, 30), 'ring': (45, 52, 30), 'pinky': (48, 54, 32), 'thumb': (18, 24, 16)},
 'cover': {'index': (28, 38, 24), 'middle': (30, 40, 26), 'ring': (33, 42, 26), 'pinky': (36, 44, 28), 'thumb': (18, 24, 16)},
 'neck_grip': {'index': (36, 46, 28), 'middle': (38, 48, 30), 'ring': (42, 50, 30), 'pinky': (44, 52, 32), 'thumb': (16, 24, 16)},
}

def curl(name, **delta):
    base = CURL_DEF[name]
    out = {}
    for fn in FINGER_NAMES:
        v = list(base[fn]); d = delta.get(fn, (0, 0, 0))
        out[fn] = (v[0] + d[0], v[1] + d[1], v[2] + d[2])
    return out

def curl_blend(a, b, s):
    out = {}
    for fn in FINGER_NAMES:
        va = a[fn]; vb = b[fn]
        out[fn] = tuple(va[k] + (vb[k] - va[k]) * s for k in range(3))
    return out

CURL = {k: curl(k) for k in CURL_DEF}

# ---------------------------------------------------------------------------
# Contact definitions (world space)
# ---------------------------------------------------------------------------
TORCH_GRIP_S = 0.235
HALF_A = WRIST_FRAC * 1.08
HALF_B = WRIST_FRAC * (0.915 * 1.08)

def torch_right_frame(rigA, f):
    butt, T = torch_state(f)
    G = butt + T * TORCH_GRIP_S
    r = torch_radius(TORCH_GRIP_S)
    hs = rigA.spec['hs']
    h0 = rigA.Arot @ Vector((0.10, -1.0, -0.04))
    C, d, n = grip_frame_right(G, T, h0, +1, r, hs, eps=0.0008)
    if f >= 364:
        s = smoothstep((f - 364) / 24.0)
        n_lay = Vector((0.10, 0.95, 0.28)); n_lay = (n_lay - T * T.dot(n_lay)).normalized()
        d_lay = (T - n_lay * n_lay.dot(T)).normalized()
        C_lay = G - n_lay * (r + WRIST_FRAC * hs + 0.0008)
        C = C.lerp(C_lay, s); d = d.lerp(d_lay, s).normalized(); n = n.lerp(n_lay, s); n = (n - d * d.dot(n)).normalized()
    return (C, d, n)

def a_left_belly(rigA, jar_l, f):
    u = Vector((-0.5, -0.8660254, 0.0))  # theta = -120 deg (left-front)
    theta = -120.0 + 0.0
    zl = 0.160; strokes = 0.0
    if 423 <= f <= 471:
        ph = (f - 423) / 48.0
        zl = 0.160 + 0.023 * math.sin(TAU * 2.0 * ph)
        strokes = math.sin(TAU * ph)
        ang = math.radians(theta + 5.0 * strokes)
        u = Vector((math.cos(ang), math.sin(ang), 0.0))
    r = jar_radius(zl)
    p = jar_l + Vector((r * u.x, r * u.y, zl))
    n = (-u).normalized()
    d = Vector((0.42, 0.10, 0.90)); d = (d - n * n.dot(d)).normalized()
    gap = 0.0008 if f >= 422 else 0.0
    C = p - n * (HALF_A + gap)
    return (C, d, n)

def a_left_jar_frame(rigA, jar_l, f):
    # held contact through hold/lift, frozen stroke phase
    return a_left_belly(rigA, jar_l, 480 if f > 471 else f)

def a_right_cup(rigA, jar_l, f=472):
    C = jar_l + Vector((-0.046, -0.034, -0.0105))
    n = Vector((0.28, -0.12, 0.952)).normalized()
    d = Vector((0.79, -0.56, 0.14)); d.normalize()
    n = (n - d * d.dot(n)).normalized()
    return (C, d, n)

def b_left_shoulder(rigB, jar_l, f):
    ang = math.radians(2.0 + 3.0 * math.sin((f - 1) * 0.035))
    u = Vector((math.cos(ang), math.sin(ang), 0.0))
    zl = 0.246 + 0.003 * math.sin((f - 1) * 0.045)
    r = jar_radius(zl)
    p = jar_l + Vector((r * u.x, r * u.y, zl))
    n = (-u + Vector((0, 0, -0.30))).normalized()
    p2 = p - Vector((0, 0, 0.0))
    C = p2 - n * (HALF_B + 0.0006)
    d = Vector((-0.90, -0.30, -0.32)); d = (d - n * n.dot(d)).normalized()
    return (C, d, n)

def b_left_lower(rigB, jar_l, f):
    theta = math.radians(-28.0); u = Vector((math.cos(theta), math.sin(theta), 0.0))
    zl = 0.108; r = jar_radius(zl)
    p = jar_l + Vector((r * u.x, r * u.y, zl))
    upness = tr([(526, 0.22), (600, 0.22), (630, 0.42), (662, 0.80), (720, 0.84)], f)
    n = (-u + Vector((0, 0, upness))).normalized()
    C = p - n * (HALF_B + 0.0010)
    d = Vector((-0.30, -0.62, -0.55)); d = (d - n * n.dot(d)).normalized()
    return (C, d, n)

def press_amount(f):
    # two gentle presses f492-500 (first slightly deeper, second lighter)
    return 1.0 * bump(f, 493.2, 1.45) + 0.55 * bump(f, 498.1, 1.5)

def b_right_cover(rigB, rigA, jar_l, f):
    theta = math.radians(-120.0); u = Vector((math.cos(theta), math.sin(theta), 0.0))
    zl = 0.160; r = jar_radius(zl)
    p = jar_l + Vector((r * u.x, r * u.y, zl))
    CA = p + u * (HALF_A + 0.0008)
    pr = press_amount(f)
    gap = 0.0022 - 0.0012 * pr
    CB = CA + u * (HALF_A + HALF_B + gap)
    n = (-u).normalized()
    d = Vector((-0.25, 0.12, 0.95)); d = (d - n * n.dot(d)).normalized()
    return (CB, d, n), pr

def b_right_neck(rigB, jar_l, f):
    theta = math.radians(-108.0); u = Vector((math.cos(theta), math.sin(theta), 0.0))
    zl = 0.286; r = jar_radius(zl)
    p = jar_l + Vector((r * u.x, r * u.y, zl))
    n = (-u).normalized()
    C = p - n * (HALF_B + 0.0010)
    d = Vector((0.42, 0.0, 0.90)); d = (d - n * n.dot(d)).normalized()
    return (C, d, n)

def b_right_shoulder_touch(rigB, jar_l, f=452):
    theta = math.radians(-58.0); u = Vector((math.cos(theta), math.sin(theta), 0.0))
    zl = 0.272; r = jar_radius(zl)
    p = jar_l + Vector((r * u.x, r * u.y, zl))
    n = (-u + Vector((0, 0, -0.15))).normalized()
    C = p - n * (HALF_B + 0.0010)
    d = Vector((-0.82, -0.25, 0.45)); d = (d - n * n.dot(d)).normalized()
    return (C, d, n)

def pocket_brush_matrix(rigB, S_B):
    M_rest = rigB.A @ Matrix.Translation(POCKET_ROOT_T * S_B) @ POCKET_AXIS_T.to_track_quat('Z', 'Y').to_matrix().to_4x4()
    return rigB.world_matrix_of_rest_frame(POCKET_BONE, M_rest)

# ---------------------------------------------------------------------------
# Brush trajectory (world) -> hand follows grip
# ---------------------------------------------------------------------------
BRUSH_T_CONTACT = Vector((-0.42, -0.82, -0.38)).normalized()
BRUSH_T_FREE = Vector((-0.24, -0.44, -0.865)).normalized()
TIP_KEYS = [(1, -46, 0.195), (10, -34, 0.165), (18, -30, 0.155), (24, -40, 0.175), (30, -56, 0.200), (38, -52, 0.185),
            (46, -34, 0.160), (54, -30, 0.145), (62, -44, 0.170), (70, -60, 0.195), (77, -52, 0.190), (84, -54, 0.190), (90, -32, 0.158)]

def brush_raw(f, jar_l, rigB):
    if f <= 90:
        # tip contact keys (theta, zloc)
        if f <= TIP_KEYS[0][0]: th, zl = TIP_KEYS[0][1], TIP_KEYS[0][2]
        elif f >= TIP_KEYS[-1][0]: th, zl = TIP_KEYS[-1][1], TIP_KEYS[-1][2]
        else:
            for i in range(len(TIP_KEYS) - 1):
                a = TIP_KEYS[i]; b = TIP_KEYS[i + 1]
                if f <= b[0]:
                    s = smoothstep((f - a[0]) / (b[0] - a[0])); th = a[1] + (b[1] - a[1]) * s; zl = a[2] + (b[2] - a[2]) * s; break
        p = jar_l + jar_point(th, zl, 0.0)
        nout = jar_normal_out(th, zl)
        tip = p + nout * 0.0004
        T = (BRUSH_T_CONTACT).normalized()
        return tip, T
    if f <= 97:
        s = smoothstep((f - 90) / 7.0)
        p = jar_l + jar_point(-32.0, 0.158, 0.0); nout = jar_normal_out(-32.0, 0.158)
        tip = p + nout * (0.0004 + 0.058 * s)
        return tip, BRUSH_T_FREE.copy()
    # free/hover keys for tip in world
    p90 = jar_l + jar_point(-32.0, 0.158, 0.0) + jar_normal_out(-32.0, 0.158) * 0.0004
    keys = [(100, p90 + jar_normal_out(-32.0, 0.158) * 0.058), (112, (0.055, -0.275, 0.955)), (130, (0.075, -0.262, 0.972)),
            (150, (0.055, -0.268, 0.950)), (168, (0.070, -0.258, 0.965)), (180, (0.060, -0.262, 0.955)),
            (186, (0.060, -0.262, 0.955)), (195, jar_l + jar_point(-42.0, 0.165, 0.0) + jar_normal_out(-42.0, 0.165) * 0.055),
            (203, jar_l + jar_point(-52.0, 0.185, 0.0) + jar_normal_out(-52.0, 0.185) * 0.045),
            (210, jar_l + jar_point(-44.0, 0.165, 0.0) + jar_normal_out(-44.0, 0.165) * 0.052),
            (219, jar_l + jar_point(-38.0, 0.155, 0.0) + jar_normal_out(-38.0, 0.155) * 0.060),
            (230, (0.17, -0.13, 0.985)), (245, (0.195, -0.085, 0.955)), (262, (0.205, -0.06, 0.938)),
            (298, (0.208, -0.055, 0.935)), (330, (0.212, -0.045, 0.938)), (360, (0.215, -0.04, 0.945)),
            (366, (0.225, -0.02, 0.965))]
    tip = tr(keys, f)
    return tip, BRUSH_T_FREE.copy()

def brush_world(f, jar_l, rigB, S_B):
    M_pocket = pocket_brush_matrix(rigB, S_B)
    if f >= 389:
        return M_pocket
    tip, T = brush_raw(f, jar_l, rigB)
    root = tip - T * BRUSH_LEN
    M = Matrix.Translation(root) @ T.to_track_quat('Z', 'Y').to_matrix().to_4x4()
    if f > 360:
        s = smoothstep((f - 362) / 27.0)
        p_root = M_pocket.to_translation(); q_pocket = M_pocket.to_quaternion(); q_raw = M.to_quaternion()
        root2 = root.lerp(p_root, s)
        q = q_raw.slerp(q_pocket, s)
        return Matrix.Translation(root2) @ q.to_matrix().to_4x4()
    return M

def b_right_from_brush(M, rigB, f):
    root = M.to_translation(); T = M.to_3x3() @ Vector((0, 0, 1)); G = root + T * 0.085
    r = 0.0080
    h0 = Vector((-0.22, -0.42, -0.88))
    C, d, n = grip_frame_right(G, T, h0, -1, r, rigB.spec['hs'], eps=0.0008)
    return (C, d, n)

# ---------------------------------------------------------------------------
# Expression helper
# ---------------------------------------------------------------------------
def face_expr(raise_mm, furrow_mm, upper_mm, lower_mm, smile, frown, look_x, look_z):
    expr = {}
    for side, sfx in ((1, 'L'), (-1, 'R')):
        expr['brow.' + sfx] = Vector((-side * furrow_mm * 0.0013 + side * raise_mm * 0.0001, -abs(furrow_mm) * 0.0003, raise_mm * 0.001 - abs(furrow_mm) * 0.00025))
        expr['upper_lid.' + sfx] = Vector((0, -max(0.0, upper_mm) * 0.0003, upper_mm * 0.001))
        expr['lower_lid.' + sfx] = Vector((0, 0, lower_mm * 0.0008))
        expr['smile.' + sfx] = Vector((side * smile * 0.0040, smile * 0.0008, smile * 0.0048))
        expr['mouth_frown'] = Vector((0, -frown * 0.0008, -frown * 0.0022 - abs(smile) * 0.0008))
    expr['eye_look'] = Vector((look_x, 0.0, look_z))
    return expr

# ---------------------------------------------------------------------------
# Character pose builders
# ---------------------------------------------------------------------------
A_PELVIS_DELTA = [(1, (0, 0, 0)), (31, (0, -0.005, 0)), (55, (0.004, -0.012, 0)), (78, (0, 0.010, 0.003)), (100, (0, -0.005, 0)), (150, (0.004, -0.015, -0.008)),
                  (180, (0, -0.012, -0.004)), (200, (0, -0.030, -0.022)), (228, (0.008, -0.045, -0.035)), (245, (0.008, -0.055, -0.045)),
                  (280, (0, -0.085, -0.08)), (298, (-0.004, -0.085, -0.075)), (330, (0, -0.03, -0.03)), (360, (0, -0.008, 0)),
                  (372, (0, -0.02, -0.035)), (392, (0.005, -0.065, -0.07)), (410, (0.010, -0.10, -0.105)), (422, (0.012, -0.125, -0.12)),
                  (471, (0.012, -0.125, -0.12)), (492, (0.012, -0.13, -0.135)), (530, (0.012, -0.135, -0.15)), (540, (0.012, -0.14, -0.158)),
                  (560, (0.012, -0.14, -0.158)), (576, (0.012, -0.135, -0.152)), (590, (0.012, -0.10, -0.115)), (605, (0.010, -0.07, -0.075)),
                  (618, (0.006, -0.05, -0.052)), (640, (0.004, -0.045, -0.048)), (662, (0.004, -0.04, -0.042)), (684, (0.002, -0.03, -0.03)),
                  (720, (0.002, -0.028, -0.028))]
A_PELVIS = [(1, (2, 0, -2)), (31, (2.5, 0, -3)), (55, (3, 0, -3)), (78, (0, 0, -5)), (100, (2, 0, -2)), (150, (3, 0, 0)), (180, (2, 0, 0)),
            (210, (5, 0, 0)), (245, (8, -1.5, 0)), (285, (11, -1, 0)), (298, (10, 0, 0)), (330, (5, 0, 0)), (360, (3, 0, 0)),
            (392, (11, 0, 2)), (422, (17, 1, 4)), (471, (17, 1, 4)), (480, (17.5, 1.5, 4)), (492, (19, 2, 5)), (500, (20, 2, 6)),
            (530, (20, 2, 6)), (540, (21, 2, 6)), (576, (21, 2, 6)), (590, (16, 2, 6)), (605, (12, 2, 6)), (618, (9, 2, 5)),
            (640, (7, 3, 6)), (662, (6, 3, 7)), (676, (6, 3.5, 8)), (695, (5.5, 3.5, 8)), (720, (5.5, 3.5, 8))]
A_SPINE_P = [(1, 7), (31, 8), (55, 10), (78, 2), (100, 7), (125, 8), (150, 9), (180, 8), (200, 13), (228, 15), (245, 19), (285, 26), (298, 24),
             (330, 15), (360, 11), (392, 24), (410, 30), (422, 32), (471, 32), (480, 33), (492, 35), (500, 37), (520, 37), (540, 38),
             (576, 38), (590, 33), (605, 26), (618, 19), (640, 16), (655, 17), (684, 15), (700, 14), (720, 14)]
A_SPINE_Y = [(1, 0), (55, -2), (78, -3), (95, 0), (150, 2), (180, 0), (228, -1), (285, 0), (330, 2), (360, 4), (392, 2), (422, 4), (471, 4),
             (492, 6), (500, 8), (530, 6), (540, 6), (576, 6), (640, 6), (668, 7), (684, 9), (720, 8)]
A_SPINE_R = [(1, 0), (78, -2), (100, 0), (150, 0.5), (180, 0), (228, -0.5), (285, 0), (360, 0.5), (392, 2), (422, 3), (471, 3), (492, 5),
             (530, 6), (540, 6), (576, 6), (605, 5), (640, 5), (684, 9), (720, 9)]
A_NECK = [(1, (4, 0, 5)), (31, (0, 0, 12)), (55, (-4, 0, 24)), (78, (-10, -3, 30)), (95, (-4, 0, 10)), (110, (2, 0, 22)), (140, (3, 0, 10)),
          (160, (2, 0, 4)), (180, (2, 0, 8)), (200, (8, 0, 2)), (228, (6, 0, 0)), (260, (12, 0, 0)), (285, (18, 0, 0)), (298, (14, 0, 2)),
          (315, (10, 0, 6)), (335, (6, 0, 18)), (348, (4, 0, 24)), (360, (3, 0, 26)), (378, (16, 0, 8)), (392, (22, 0, 4)),
          (410, (22, 0, 6)), (422, (20, 3, 8)), (450, (18, 4, 10)), (471, (17, 4, 8)), (478, (15, 4, 4)), (492, (20, 2, 4)),
          (500, (24, 5, 12)), (511, (20, 5, 15)), (525, (18, 4, 14)), (532, (15, 4, 12)), (540, (14, 4, 12)), (576, (14, 4, 12)),
          (590, (10, 2, 10)), (606, (2, 0, 8)), (618, (-6, 0, 6)), (640, (-8, 0, 4)), (655, (-6, 4, 8)), (668, (-8, 4, 8)),
          (684, (-2, 6, 14)), (698, (-10, 6, 12)), (720, (-11, 6, 12))]
A_HEAD = [(1, (2, 0, 6)), (31, (-2, 0, 14)), (55, (-6, 0, 22)), (78, (-12, -4, 24)), (95, (-4, 0, 4)), (112, (2, 0, 16)), (140, (2, 0, 8)),
          (160, (3, 0, 4)), (180, (3, 0, 8)), (200, (6, 0, 3)), (228, (2, 0, 0)), (260, (8, 0, 0)), (285, (12, 0, 0)), (298, (6, 0, 2)),
          (315, (4, 0, 4)), (335, (2, 0, 14)), (348, (0, 0, 20)), (360, (-1, 0, 22)), (378, (8, 0, 6)), (392, (12, 0, 2)),
          (410, (10, 0, 4)), (422, (10, 4, 8)), (450, (8, 5, 8)), (471, (6, 5, 6)), (478, (5, 5, 3)), (492, (12, 3, 4)),
          (500, (16, 8, 10)), (511, (12, 8, 12)), (525, (10, 6, 10)), (532, (8, 5, 8)), (540, (7, 5, 8)), (576, (8, 5, 8)),
          (590, (4, 3, 6)), (606, (-4, 0, 4)), (618, (-10, 0, 2)), (640, (-10, 0, 0)), (655, (-6, 4, 6)), (668, (-8, 4, 6)),
          (684, (0, 8, 14)), (698, (-10, 8, 10)), (720, (-11, 8, 10))]
A_BROW = [(1, 0, 0), (31, 0, 0), (55, 0.5, 0), (72, 3.0, 0), (78, 5.0, 0), (90, 2.0, 0), (110, 1.2, 0), (140, 0.6, 0), (153, 2.2, -0.2),
          (180, 0.4, 0), (200, 0.2, 0), (228, -0.2, -0.6), (245, -0.8, -1.0), (270, 0.0, -0.3), (285, 1.2, -0.2), (298, 3.2, 0.6),
          (315, 2.0, 0), (330, 1.0, 0), (360, 0.6, 0), (392, 0.0, 0), (420, -1.0, -0.8), (440, -0.6, -0.5), (460, 0.0, 0.0), (478, 1.2, 0.4),
          (500, 0.6, 0.2), (532, -0.5, 0), (576, 0.8, 0), (590, 3.2, 0.3), (606, 2.0, 0), (618, 1.2, 0), (640, 1.8, 0.2), (668, 2.4, 0.2),
          (684, 4.2, 1.2), (698, 4.0, 1.2), (720, 4.0, 1.2)]
A_EYES = [(1, -0.2, 0.0, -0.3), (55, 0.2, 0.0, -0.1), (72, 1.2, 0.0, 0.0), (78, 2.2, -0.1, -0.1), (95, 0.6, 0.1, -0.2), (110, 0.0, 0.2, 0.0),
          (153, 0.4, 0.0, 0.0), (180, 0.0, 0.2, 0.0), (228, -0.3, 0.0, 0.0), (285, -0.8, 0.0, 0.0), (298, 0.6, 0.1, 0.0), (315, -0.2, 0.0, 0.0),
          (360, 0.0, 0.2, 0.0), (422, -0.8, 0.2, 0.0), (478, -0.4, 0.4, 0.0), (500, -0.6, 0.5, 0.0), (540, -0.5, 0.4, 0.0), (576, -0.2, 0.4, 0.0),
          (590, 1.0, 0.6, 0.0), (618, 0.2, 0.6, 0.0), (640, 0.2, 0.5, 0.0), (684, 0.8, 0.8, 0.0), (720, 0.8, 0.8, 0.0)]
A_SMILE = [(1, 0.05), (78, 0.0), (110, 0.15), (125, 0.3), (140, 0.45), (150, 0.4), (160, 0.1), (180, 0.05), (228, -0.15), (260, -0.3),
           (298, -0.4), (330, -0.2), (360, 0.1), (422, 0.05), (471, 0.2), (478, 0.35), (500, 0.45), (515, 0.4), (540, 0.25), (576, 0.3),
           (590, 0.45), (618, 0.55), (640, 0.5), (662, 0.55), (684, 0.85), (700, 0.8), (720, 0.8)]
A_FROWN = [(1, 0.0), (78, -0.1), (125, -0.3), (228, 0.4), (260, 0.7), (298, 0.9), (320, 0.6), (360, 0.2), (422, 0.25), (478, 0.0), (500, -0.3),
           (532, 0.0), (576, 0.0), (590, -0.2), (684, -0.4), (720, -0.4)]
A_JAW = [(1, 2), (30, 2), (55, 3), (78, 9), (95, 4), (125, 3), (140, 5), (152, 3), (180, 2), (200, 3), (228, 4), (270, 7), (285, 8), (298, 9),
         (306, 2), (320, 2), (360, 2), (392, 3), (422, 4), (471, 3), (490, 3), (500, 5), (512, 2), (532, 3), (540, 4), (576, 5), (590, 4),
         (618, 3), (655, 3), (684, 5), (695, 3), (720, 3)]
A_LOOK = [(1, (-0.003, -0.001)), (31, (-0.004, -0.002)), (50, (0.002, 0.002)), (78, (0.004, 0.003)), (95, (0.002, -0.002)), (125, (0.003, 0.0)),
          (140, (0.004, 0.0)), (153, (0.004, 0.001)), (180, (0.004, 0.0)), (200, (0.0, -0.002)), (228, (-0.003, 0.001)), (270, (0.0, -0.002)),
          (298, (0.001, -0.002)), (330, (0.003, -0.001)), (360, (0.004, 0.0)), (392, (0.001, -0.003)), (422, (0.001, -0.003)), (471, (0.001, -0.003)),
          (500, (0.004, 0.0)), (540, (0.004, 0.0)), (576, (0.001, -0.003)), (640, (0.001, -0.003)), (684, (0.005, 0.0)), (698, (0.004, 0.003)), (720, (0.004, 0.003))]

def pose_A(rigA, f, handL, handR, curlL, curlR, shoulder_frame=None, shoulder_settle=1.0):
    pose = {}
    pose['pelvis_delta'] = tr(A_PELVIS_DELTA, f)
    pose['pelvis'] = tr(A_PELVIS, f)
    sp = tr(A_SPINE_P, f); sy = tr(A_SPINE_Y, f); sr = tr(A_SPINE_R, f)
    pose['spine'] = [(sp * 0.28, sr * 0.25, sy * 0.20), (sp * 0.34, sr * 0.35, sy * 0.35), (sp * 0.38, sr * 0.40, sy * 0.45)]
    pose['neck'] = tr(A_NECK, f)
    pose['head'] = tr(A_HEAD, f)
    pose['jaw'] = tr(A_JAW, f)
    b = tr(A_BROW, f); e = tr(A_EYES, f); lk = tr(A_LOOK, f)
    sm = tr(A_SMILE, f); fr = tr(A_FROWN, f)
    pose['expr'] = face_expr(b[0], b[1], e[0], e[1], sm, fr, lk[0], lk[1])
    # breathing / effort shoulders
    breath = math.sin(TAU * (f / 76.0) + 0.4)
    effort = tr([(1, 0.0), (228, 0.5), (245, 0.4), (285, -0.8), (300, -1.8), (320, -0.6), (360, 0.0), (392, 0.4), (422, 0.2), (500, 1.0),
                 (532, 0.6), (576, 1.2), (590, 1.6), (618, 1.2), (662, 0.4), (684, 0.6), (720, 0.4)], f)
    pose['clav'] = {'L': (effort + 0.6 * breath, 2.0 + effort), 'R': (effort + 0.6 * breath + 1.0, 1.0 + effort * 0.5)}
    wind = smoothstep((f - 208) / 12.0) * (1.0 - smoothstep((f - 243) / 22.0))
    sw = math.sin(TAU * (f - 1) / 24.0 * 2.1) * wind + 0.22 * math.sin(TAU * (f - 1) / 24.0 * 0.62)
    drift = 0.35 * math.sin(TAU * (f - 1) / 24.0 * 0.45 + 0.5)
    pose['scarf'] = ((wind * 18.0 + sw * 3.2, sw * 2.0, sw * 1.5), (wind * 26.0 + sw * 6.0 + drift + tr([(1, 0.0), (576, 0.0), (590, 5.0), (618, -1.0), (640, 0.0), (720, 0.0)], f), sw * 1.0, 0.0))
    hL = handL; hR = handR
    if shoulder_frame is not None:
        # shoulder_frame already carries the light-touch/settle offset (ar_shoulder_extra)
        hR = shoulder_frame
    pose['hands'] = {'L': {'palm': hL[0], 'd': hL[1], 'n': hL[2]}, 'R': {'palm': hR[0], 'd': hR[1], 'n': hR[2]}}
    pose['fingers'] = {'L': curlL, 'R': curlR}
    # elbow pole hints: keep elbows out and down, slightly toward camera so arms read clearly
    pose['poles'] = {'L': Vector((0.55, -0.75, -0.35)), 'R': Vector((-0.55, -0.70, -0.45))}
    return pose

B_PELVIS_DELTA = [(1, (0.0, -0.03, -0.035)), (31, (0.0, -0.035, -0.04)), (78, (0.0, -0.012, -0.012)), (92, (0.0, -0.005, -0.006)),
                  (125, (0.0, 0.006, -0.003)), (150, (0.0, -0.01, -0.012)), (180, (0.0, -0.02, -0.022)), (200, (0.0, -0.035, -0.035)),
                  (224, (0.0, -0.022, -0.022)), (245, (0.0, -0.012, -0.014)), (285, (0.0, -0.02, -0.022)), (315, (0.0, -0.025, -0.028)),
                  (345, (0.0, -0.012, -0.014)), (360, (0.0, -0.002, 0.0)), (372, (0.0, -0.025, -0.035)), (392, (-0.008, -0.045, -0.052)),
                  (405, (-0.02, -0.07, -0.078)), (430, (-0.035, -0.10, -0.100)), (452, (-0.045, -0.125, -0.12)), (478, (-0.05, -0.135, -0.13)),
                  (500, (-0.05, -0.14, -0.136)), (526, (-0.045, -0.145, -0.148)), (540, (-0.045, -0.15, -0.156)), (576, (-0.045, -0.15, -0.156)),
                  (590, (-0.04, -0.115, -0.12)), (605, (-0.03, -0.085, -0.088)), (618, (-0.022, -0.06, -0.062)), (635, (-0.02, -0.052, -0.055)),
                  (655, (-0.02, -0.052, -0.052)), (662, (-0.02, -0.055, -0.054)), (676, (-0.015, -0.045, -0.044)), (690, (-0.012, -0.034, -0.032)),
                  (720, (-0.012, -0.03, -0.03))]
B_PELVIS = [(1, (14, 0, 0)), (31, (15, 0, 0)), (78, (6, 0, 0)), (92, (4, 0, 0)), (125, (4, 0, -2)), (150, (8, 0, 0)), (180, (10, 0, 0)),
            (200, (12, 0, 0)), (224, (8, 0, 0)), (245, (6, 0, 0)), (285, (8, 0, 0)), (315, (10, 0, 0)), (360, (8, 0, 0)),
            (392, (14, 0, 0)), (422, (18, -1, -2)), (452, (20, -1, -3)), (478, (21, -1, -4)), (500, (22, -1, -4)), (526, (22, -1, -4)),
            (540, (23, -1, -4)), (576, (23, -1, -4)), (590, (17, -1, -3)), (605, (12, -1, -2)), (618, (8, 0, -1)), (640, (6, 0, 0)),
            (662, (6, 0, 1)), (684, (4, 0, 2)), (720, (4.5, 0, 2))]
B_SPINE_P = [(1, 38), (31, 40), (78, 20), (92, 16), (125, 14), (150, 22), (180, 28), (200, 32), (224, 22), (245, 16), (260, 20), (285, 26),
             (315, 22), (335, 14), (350, 10), (360, 8), (372, 18), (392, 26), (410, 32), (430, 36), (452, 38), (478, 39), (500, 41),
             (526, 41), (540, 42), (576, 42), (590, 36), (605, 28), (618, 21), (640, 18), (662, 20), (684, 16), (700, 16), (720, 16)]
B_SPINE_Y = [(1, 0), (78, 4), (125, 6), (150, 0), (180, 0), (224, -2), (285, 4), (330, 8), (360, 12), (372, 4), (392, -2), (430, -8),
             (452, -14), (478, -18), (500, -19), (526, -15), (540, -15), (576, -15), (605, -8), (618, -2), (640, 0), (662, 2), (684, 5), (720, 4)]
B_SPINE_R = [(1, 0), (78, 1), (92, 1), (150, 0), (200, 0), (360, 1), (392, -1), (430, -4), (452, -6), (478, -7), (500, -8), (526, -6),
             (540, -6), (576, -6), (605, -4), (618, -2), (640, -3), (684, -2), (720, -2)]
B_NECK = [(1, (10, 0, 0)), (35, (6, 0, 0)), (60, (-4, 0, 6)), (78, (-10, 0, 8)), (95, (-8, 0, 10)), (112, (-8, 0, 10)), (130, (-2, 0, -8)),
          (150, (0, 0, -6)), (180, (4, 0, 0)), (200, (8, 0, 4)), (224, (4, 0, 2)), (232, (2, 0, -10)), (250, (-2, 0, -16)),
          (270, (2, 0, -14)), (285, (6, 0, -12)), (298, (8, 0, -14)), (310, (6, 0, -16)), (330, (2, 0, -18)), (345, (0, 0, -22)),
          (360, (0, 0, -24)), (372, (12, 0, 4)), (389, (10, 0, 0)), (396, (14, 0, 14)), (420, (18, 0, 10)), (440, (16, 0, 8)),
          (452, (14, 0, 4)), (470, (14, 0, 2)), (478, (16, 0, 4)), (492, (18, 0, 4)), (500, (16, -3, 0)), (511, (15, -3, -4)),
          (526, (10, -2, -9)), (540, (6, -1, -12)), (560, (4, -1, -14)), (576, (8, 0, -2)), (590, (10, 0, 4)), (605, (4, 0, 4)),
          (618, (-2, 0, 2)), (640, (-4, 0, 0)), (662, (-4, 0, 0)), (680, (-6, 0, -10)), (690, (-8, 0, 2)), (698, (-9, 0, 16)), (720, (-9.5, 0, 16))]
B_HEAD = [(1, (10, 0, 0)), (35, (6, 0, 2)), (60, (-6, 0, 6)), (78, (-12, 0, 10)), (92, (-8, 0, 8)), (112, (-8, 0, 8)), (130, (-2, 0, -8)),
          (150, (2, 0, -2)), (180, (4, 0, 2)), (200, (8, 0, 2)), (224, (4, 0, 0)), (235, (0, 0, -10)), (250, (-4, 0, -18)), (275, (4, 0, -12)),
          (290, (8, 0, -10)), (300, (4, 0, -12)), (315, (0, 0, -16)), (335, (-2, 0, -20)), (348, (-2, 0, -20)), (360, (-1, 0, -18)),
          (372, (10, 0, 4)), (392, (8, 0, 0)), (398, (10, 0, 16)), (420, (14, 0, 12)), (440, (12, 0, 8)), (452, (10, 0, 4)), (470, (10, 0, 2)),
          (478, (12, 0, 2)), (492, (14, 0, 4)), (500, (10, -5, -4)), (511, (8, -5, -8)), (526, (5, -3, -9)), (540, (3, 0, -10)),
          (560, (2, 0, -11)), (576, (6, 0, -2)), (590, (6, 0, 2)), (605, (2, 0, 2)), (618, (-2, 0, 0)), (640, (-4, 0, 0)), (662, (-4, 0, 0)),
          (680, (-4, 0, -10)), (690, (-6, 0, 4)), (698, (-13, 0, 10)), (720, (-14, 0, 10))]
B_BROW = [(1, 0.3, 0), (35, 0.4, 0), (70, 1.8, 0), (78, 4.5, 0), (95, 3.0, 0), (110, 2.2, 0), (130, 1.2, 0), (150, 1.6, 0), (180, 0.6, 0),
          (200, 0.2, 0), (228, 0.6, -0.6), (245, 1.6, -0.4), (270, 0.2, -0.6), (285, 0.8, -0.4), (298, 2.6, -0.2), (315, 1.6, -0.2),
          (330, 1.4, -0.2), (360, 0.8, -0.2), (380, 0.0, 0), (420, -0.9, -0.6), (452, 0.4, 0), (478, 1.4, 0.2), (500, 1.0, 0.3),
          (526, 0.4, 0.2), (540, 0.3, 0.2), (576, 1.2, 0.2), (590, 3.2, 0.3), (606, 2.4, 0.2), (618, 2.0, 0.1), (640, 1.6, 0.1),
          (662, 2.4, 0.3), (684, 4.2, 1.4), (698, 3.6, 1.2), (720, 3.6, 1.2)]
B_EYES = [(1, -0.3, 0.0, 0.0), (70, 0.2, 0.0, 0.0), (78, 2.0, -0.1, 0.0), (95, 0.9, 0.4, 0.0), (110, 0.4, 0.7, 0.0), (150, 0.3, 0.5, 0.0),
          (180, 0.0, 0.2, 0.0), (228, 0.6, 0.0, 0.0), (285, -0.4, 0.0, 0.0), (298, 1.2, 0.1, 0.0), (315, 0.4, 0.2, 0.0), (360, 0.1, 0.3, 0.0),
          (422, -0.7, 0.1, 0.0), (452, 0.6, 0.5, 0.0), (478, 0.2, 0.4, 0.0), (500, -0.4, 0.7, 0.0), (540, -0.3, 0.6, 0.0), (590, 0.8, 0.6, 0.0),
          (618, 0.3, 0.6, 0.0), (640, 0.2, 0.4, 0.0), (662, 0.3, 0.5, 0.0), (684, 1.4, 1.3, 0.0), (698, 1.2, 1.2, 0.0), (720, 1.2, 1.2, 0.0)]
B_SMILE = [(1, 0.1), (78, -0.05), (90, 0.1), (100, 0.45), (115, 0.70), (128, 0.65), (142, 0.5), (150, 0.4), (160, 0.15), (180, 0.1),
           (228, -0.05), (245, -0.15), (270, -0.25), (298, -0.35), (330, -0.15), (360, 0.05), (385, 0.1), (452, 0.35), (470, 0.3),
           (478, 0.4), (492, 0.55), (500, 0.65), (515, 0.5), (532, 0.3), (576, 0.3), (590, 0.45), (606, 0.4), (618, 0.75), (640, 0.65),
           (662, 0.6), (684, 0.9), (700, 0.85), (720, 0.85)]
B_FROWN = [(1, 0.05), (78, -0.1), (100, -0.3), (140, -0.2), (228, 0.1), (260, 0.35), (285, 0.5), (298, 0.6), (330, 0.3), (360, 0.1),
           (422, 0.3), (478, 0.0), (500, -0.35), (532, 0.0), (576, -0.1), (618, -0.25), (684, -0.4), (720, -0.4)]
B_JAW = [(1, 2), (30, 2), (78, 8), (95, 6), (115, 4), (140, 4), (152, 2), (180, 2), (200, 2), (228, 3), (260, 5), (285, 6), (298, 6),
         (315, 3), (360, 2), (372, 2), (389, 2), (422, 2), (452, 3), (471, 2), (478, 2), (492, 3), (500, 3), (532, 2), (565, 3),
         (576, 4), (590, 4), (618, 4), (640, 3), (684, 5), (695, 3), (720, 3)]
B_LOOK = [(1, (-0.001, -0.003)), (60, (0.0, -0.001)), (78, (0.003, 0.003)), (95, (0.004, 0.003)), (112, (0.004, 0.003)), (130, (-0.003, 0.0005)),
          (150, (-0.002, 0.0)), (180, (-0.002, -0.003)), (200, (0.0, -0.003)), (228, (-0.002, 0.001)), (250, (-0.003, 0.001)),
          (275, (-0.001, -0.002)), (298, (-0.003, 0.001)), (315, (-0.004, 0.001)), (335, (-0.003, 0.001)), (360, (-0.003, 0.001)),
          (392, (0.0, -0.003)), (420, (0.0, -0.003)), (452, (0.0, -0.003)), (478, (0.0, -0.003)), (500, (-0.004, 0.001)), (540, (-0.004, 0.001)),
          (576, (0.0, -0.003)), (618, (0.0, -0.003)), (655, (0.0, -0.003)), (684, (-0.004, 0.002)), (695, (0.002, 0.003)), (720, (0.004, 0.003))]

def pose_B(rigB, f, handL, handR, curlL, curlR):
    pose = {}
    pose['pelvis_delta'] = tr(B_PELVIS_DELTA, f)
    pose['pelvis'] = tr(B_PELVIS, f)
    sp = tr(B_SPINE_P, f); sy = tr(B_SPINE_Y, f); sr = tr(B_SPINE_R, f)
    pose['spine'] = [(sp * 0.28, sr * 0.25, sy * 0.20), (sp * 0.34, sr * 0.35, sy * 0.35), (sp * 0.38, sr * 0.40, sy * 0.45)]
    pose['neck'] = tr(B_NECK, f)
    pose['head'] = tr(B_HEAD, f)
    pose['jaw'] = tr(B_JAW, f)
    b = tr(B_BROW, f); e = tr(B_EYES, f); lk = tr(B_LOOK, f); sm = tr(B_SMILE, f); fr = tr(B_FROWN, f)
    pose['expr'] = face_expr(b[0], b[1], e[0], e[1], sm, fr, lk[0], lk[1])
    breath = math.sin(TAU * (f / 68.0) + 1.3)
    effort = tr([(1, 0.0), (78, 1.2), (100, 0.6), (150, 0.2), (228, 0.8), (245, 0.2), (285, -0.4), (300, -1.0), (330, -0.4), (360, 0.0),
                 (452, 0.2), (500, 1.0), (532, 0.8), (576, 1.4), (590, 1.8), (618, 1.6), (662, 0.6), (684, 0.8), (720, 0.4)], f)
    pose['clav'] = {'L': (effort + 0.5 * breath, 1.0 + effort * 0.8), 'R': (effort + 0.5 * breath + 1.5, 3.0 + effort * 1.2)}
    pose['hands'] = {'L': {'palm': handL[0], 'd': handL[1], 'n': handL[2]}, 'R': {'palm': handR[0], 'd': handR[1], 'n': handR[2]}}
    pose['fingers'] = {'L': curlL, 'R': curlR}
    pose['poles'] = {'L': Vector((0.72, -0.42, -0.30)), 'R': Vector((-0.62, -0.42, -0.38))}
    return pose

# ---------------------------------------------------------------------------
# Lights & cameras
# ---------------------------------------------------------------------------
def _light(name, kind, coll, energy, color_hex, loc=(0, 0, 0), direction=None, size=0.1, spot_deg=45.0, blend=0.5):
    ld = bpy.data.lights.new(name, kind)
    ld.energy = energy
    c = srgb(color_hex); ld.color = (c[0], c[1], c[2])
    if kind == 'POINT': ld.shadow_soft_size = size
    elif kind == 'SPOT':
        ld.spot_size = math.radians(spot_deg); ld.spot_blend = blend; ld.shadow_soft_size = size
    elif kind == 'AREA': ld.shape = 'DISK'; ld.size = size
    ob = bpy.data.objects.new(name, ld); coll.objects.link(ob)
    ob.location = loc
    if direction is not None:
        ob.rotation_mode = 'QUATERNION'
        ob.rotation_quaternion = Vector(direction).normalized().to_track_quat('-Z', 'Y')
    return ob

def build_lights(coll):
    L = {}
    # torch key: parented to the animated torch light anchor (follows head, incl. laying flat)
    k = _light('LIGHT_Torch_Key', 'POINT', coll, 0.0, '#FFB25C', size=0.045)
    L['key'] = k
    f = _light('LIGHT_Torch_Fill', 'AREA', coll, 0.0, '#FFC482', loc=(-0.85, -1.45, 1.75), direction=(0.45, 1.0, -0.35), size=1.3)
    L['fill'] = f
    w = _light('LIGHT_Mural_Wash', 'SPOT', coll, 0.0, '#FFD2A0', loc=(0.05, -0.45, 3.25), direction=(0.25, 1.0, -0.42), size=0.12, spot_deg=78.0, blend=0.65)
    L['mural'] = w
    rg = _light('LIGHT_Embers_Glow', 'POINT', coll, 0.0, '#FF5A24', size=0.05)
    L['embers'] = rg
    L['rimA'] = _light('LIGHT_Cool_Rim_A', 'SPOT', coll, 0.0, '#5C86B8', loc=(-1.42, 1.62, 2.55), direction=(0.95, -0.72, -0.82), size=0.14, spot_deg=48.0, blend=0.65)
    L['rimB'] = _light('LIGHT_Cool_Rim_B', 'SPOT', coll, 0.0, '#6C9AD0', loc=(1.55, 1.42, 2.42), direction=(-1.05, -0.72, -0.85), size=0.14, spot_deg=48.0, blend=0.65)
    L['sky'] = _light('LIGHT_Sky_Shaft', 'SPOT', coll, 0.0, '#BFE0F2', loc=(1.30, 0.55, 3.95), direction=(-0.52, -0.38, -1.0), size=0.2, spot_deg=34.0, blend=0.55)
    L['skyfill'] = _light('LIGHT_Sky_Fill', 'AREA', coll, 0.0, '#9CC4E4', loc=(-0.55, -1.85, 1.95), direction=(0.35, 1.0, -0.35), size=1.6)
    L['plinth'] = _light('LIGHT_Plinth_Bounce', 'AREA', coll, 0.0, '#FFB878', loc=(0.0, -1.0, 1.25), direction=(0.0, 0.75, -0.66), size=0.9)
    L['muralcool'] = _light('LIGHT_Mural_Cool', 'SPOT', coll, 0.0, '#7FA6D6', loc=(0.3, -0.35, 3.3), direction=(0.08, 1.0, -0.40), size=0.15, spot_deg=76.0, blend=0.7)
    L['gold'] = _light('LIGHT_Jar_Gold', 'SPOT', coll, 0.0, '#F2C078', loc=(0.02, -0.72, 1.07), direction=(0.0, 1.0, -0.20), size=0.08, spot_deg=36.0, blend=0.6)
    return L

def key_light_data(ob, f, energy, color=None):
    d = ob.data
    d.energy = max(0.0, energy)
    d.keyframe_insert('energy', frame=f)
    if color is not None:
        d.color = color
        d.keyframe_insert('color', frame=f)

def key_mat_input(matname, input_name, f, value):
    m = bpy.data.materials.get(matname)
    if m is None or m.node_tree is None: return
    for n in m.node_tree.nodes:
        if n.type == 'BSDF_PRINCIPLED' and input_name in n.inputs:
            n.inputs[input_name].default_value = value
            n.inputs[input_name].keyframe_insert('default_value', frame=f)
            return

def key_alpha(matname, f, value):
    key_mat_input(matname, 'Alpha', f, value)

# camera animation curves: return (pos, target)
def cam_state(which, f):
    t = (f - 1) / 24.0
    if which == 'S01':
        s = smoothstep(smoothstep((f - 1) / 179.0))
        pos = Vector((-1.30, -4.15, 1.52)).lerp(Vector((-0.32, -2.85, 1.24)), s)
        tgt = Vector((0.02, 0.46, 1.12)).lerp(Vector((0.05, 0.50, 1.01)), s)
        # gentle arc
        pos += Vector((0.06 * math.sin(PI * s), 0.0, 0.0))
        return pos, tgt
    if which == 'S02':
        s = smoothstep(min(1.0, (f - 181) / 149.0))  # ease out complete ~f330
        pos = Vector((-0.72, -2.42, 1.44)).lerp(Vector((-0.24, -2.05, 1.37)), s)
        tgt = Vector((-0.03, 0.22, 1.36)).lerp(Vector((-0.02, 0.25, 1.30)), s)
        arc = Vector((-0.05 * math.sin(PI * s), 0.0, 0.012 * math.sin(PI * s)))
        hold = smoothstep((f - 320) / 16.0)
        br = Vector((0.004 * math.sin(TAU * t / 3.6), 0.0, 0.006 * math.sin(TAU * t / 3.2)))
        return pos + arc + br * hold, tgt + Vector((0, 0, 0.004 * math.sin(TAU * t / 3.2))) * hold
    if which == 'S03':
        u = smoothstep((f - 361) / 124.0)
        v = smoothstep((f - 511) / 29.0)
        p0 = Vector((-0.50, -2.85, 1.10)); p1 = Vector((-0.16, -2.26, 1.035))
        t0 = Vector((0.0, 0.32, 1.16)); t1 = Vector((0.0, 0.34, 1.19))
        pos = p0.lerp(p1, u) + Vector((0, 0, 0.012 * v)); tgt = t0.lerp(t1, u) + Vector((0, 0, 0.10 * v))
        return pos + Vector((0.05 * math.sin(PI * u), 0, 0)), tgt
    # S04
    u = smoothstep((f - 576) / 84.0)
    base_p = Vector((-0.55, -2.35, 0.62)); base_t = Vector((0.02, 0.25, 1.10)); end_t = Vector((0.035, 0.27, 1.205))
    off = base_p - base_t
    ang = math.radians(18.0) * u
    ca, sa = math.cos(ang), math.sin(ang)
    off2 = Vector((off.x * ca - off.y * sa, off.x * sa + off.y * ca, off.z))
    tgt = base_t.lerp(end_t, u)
    pos = tgt + off2 + Vector((0, 0, 0.12 * u))
    w = smoothstep((f - 541) / 14.0)
    br = Vector((0.003 * math.sin(TAU * t / 3.8), 0.0, 0.005 * math.sin(TAU * t / 3.3 + 0.5)))
    return pos + br * (0.35 + 0.65 * w), tgt + Vector((0, 0, 0.003 * math.sin(TAU * t / 3.3))) * w

# ---------------------------------------------------------------------------
# BFX and stage bake
# ---------------------------------------------------------------------------
def key_obj_transform(ob, f, loc, quat=None, scale=None):
    ob.location = loc; ob.keyframe_insert('location', frame=f)
    if quat is not None:
        ob.rotation_mode = 'QUATERNION'; ob.rotation_quaternion = quat; ob.keyframe_insert('rotation_quaternion', frame=f)
    if scale is not None:
        ob.scale = scale; ob.keyframe_insert('scale', frame=f)

def flicker(f):
    t = (f - 1) / 24.0
    return 1.0 + 0.085 * math.sin(TAU * 3.1 * t) + 0.055 * math.sin(TAU * 5.3 * t + 1.3) + 0.045 * math.sin(TAU * 2.2 * t + 2.1) + 0.028 * math.sin(TAU * 7.3 * t + 0.6)

def wind(f):
    return bump(f, 229.0, 26.0)

def bake_stage(f, ctx, lights, tcache=None):
    torch = ctx['torch']; jar = ctx['jar']; brush = ctx['brush']; rigB = ctx['B']['rig']; S_B = ctx['B']['S']
    # jar
    jl = jar_loc(f)
    jar.location = jl; jar.keyframe_insert('location', frame=f)
    # torch root
    butt, T = torch_state(f)
    root = torch['root']; root.rotation_mode = 'QUATERNION'
    root.location = butt; root.rotation_quaternion = T.to_track_quat('Z', 'Y')
    root.keyframe_insert('location', frame=f); root.keyframe_insert('rotation_quaternion', frame=f)
    Mroot = Matrix.Translation(butt) @ T.to_track_quat('Z', 'Y').to_matrix().to_4x4()
    root.matrix_world = Mroot
    # brush: rigid world transform baked every frame (jar sweep -> hover -> vest pocket)
    Mbrush = brush_world(f, jl, rigB, S_B)
    broot = brush['root']
    broot.location = Mbrush.to_translation(); broot.rotation_mode = 'QUATERNION'; broot.rotation_quaternion = Mbrush.to_quaternion()
    broot.keyframe_insert('location', frame=f); broot.keyframe_insert('rotation_quaternion', frame=f)
    # flame: burn through f297, out at f298
    burn = (f <= 297)
    fl = torch['flame_root']
    t = (f - 1) / 24.0
    wd = wind(f)
    collapse = tr([(1, 1.0), (250, 1.0), (270, 0.86), (285, 0.68), (297, 0.52), (298, 0.0)], f, smooth=True)
    dance = 1.0 + 0.05 * math.sin(TAU * 4.2 * t) + 0.035 * math.sin(TAU * 6.7 * t + 0.8)
    if burn:
        fl.scale = (collapse * dance * (1.0 + 0.18 * wd), collapse * dance * 0.94, collapse * (1.0 + 0.34 * wd) * (1.0 + 0.06 * math.sin(TAU * 3.4 * t)))
        fl.rotation_euler = (0.0, math.radians(-26.0 * wd - 4.0 * wd * math.sin(TAU * 5.0 * t)), 0.0)
    else:
        fl.scale = (0.001, 0.001, 0.001); fl.rotation_euler = (0, 0, 0)
    fl.keyframe_insert('scale', frame=f); fl.keyframe_insert('rotation_euler', frame=f)
    for child, nm in zip(sorted([c for c in fl.children], key=lambda o: o.name), ('core', 'outer', 'mid')):
        pass
    # flame child wobble by name
    for nm, k1 in (('FX_Torch_Flame_Core', (1.0, 1.0, 1.0)), ('FX_Torch_Flame_Mid', (1.06, 1.04, 1.02)), ('FX_Torch_Flame_Outer', (1.1, 1.08, 1.03))):
        co = bpy.data.objects.get(nm)
        if co is not None and burn:
            wob = 1.0 + 0.06 * math.sin(TAU * (4.6 + 0.7 * k1[0]) * t + k1[1])
            co.scale = (wob, wob * (0.98 + 0.03 * math.sin(TAU * 5.1 * t + k1[2])), 1.0 + (wob - 1.0) * 1.9)
            co.location = (0.012 * wd * math.sin(TAU * 5.2 * t + k1[1]), 0.0, 0.0)
            co.keyframe_insert('scale', frame=f); co.keyframe_insert('location', frame=f)
    # embers & specks
    em = torch['embers']; sp = torch['specks']
    for ob in (em, sp):
        ob.rotation_mode = 'XYZ'
    if 298 <= f <= 389:
        ph = (f - 298) / 91.0
        pulse = 0.58 + 0.42 * math.sin(TAU * (f - 298) / 9.5) * (0.6 + 0.4 * math.sin(TAU * (f - 298) / 23.0))
        decay = (1.0 - smoothstep(ph)) ** 0.75
        s = max(0.65, 1.0 + 0.05 * math.sin(TAU * (f - 298) / 11.0))
        em.scale = (s, s, s); em.rotation_euler = (0.0, 0.0, 0.02 * (f - 298))
        e_mat = pulse * decay
        hot = e_mat
        key_mat_input('MAT_Ember', 'Emission Strength', f, max(0.0, 5.5 * e_mat))
        key_mat_input('MAT_Ember_Hot', 'Emission Strength', f, max(0.0, 9.0 * hot))
    else:
        if f < 298:
            key_mat_input('MAT_Ember', 'Emission Strength', f, 0.0); key_mat_input('MAT_Ember_Hot', 'Emission Strength', f, 0.0)
        else:
            key_mat_input('MAT_Ember', 'Emission Strength', f, 0.0); key_mat_input('MAT_Ember_Hot', 'Emission Strength', f, 0.0)
        em.scale = (1, 1, 1); em.rotation_euler = (0, 0, 0)
    em.keyframe_insert('scale', frame=f); em.keyframe_insert('rotation_euler', frame=f)
    if burn:
        # specks swirl upward around the head
        sp.rotation_euler = (0.0, 0.0, t * 1.15)
        sp.location = (0.008 * math.sin(TAU * 1.3 * t), 0.006 * math.cos(TAU * 1.1 * t), 0.03 * (t * 0.9 % 1.0) / 0.1 * 0.055 + 0.02 * math.sin(TAU * 2.0 * t))
        if f < 298:
            key_mat_input('MAT_Ember', 'Emission Strength', f, 4.0 + 1.0 * math.sin(TAU * 4.0 * t)); key_mat_input('MAT_Ember_Hot', 'Emission Strength', f, 9.0 + 2.0 * math.sin(TAU * 6.0 * t + 1.0))
    sp.keyframe_insert('rotation_euler', frame=f); sp.keyframe_insert('location', frame=f)
    # hide_render keys (only at boundaries for flame/embers/specks)
    # smoke
    sm_vis = (f >= 286)
    for k, so in enumerate(torch['smoke']):
        if sm_vis:
            head = butt + T * TORCH_HEAD_S
            age = (f - 286) / 24.0
            grow = tr([(286, 0.15), (298, 0.42), (312, 0.82), (340, 1.0), (720, 1.0)], f)
            sway = 0.035 * math.sin(TAU * age / 4.6 + k * 1.7)
            tilt = Vector((sway + 0.03 * k * (-1) ** k, 0.015 * math.sin(TAU * age / 5.3 + k), 0.0))
            desired = Matrix.Translation(head + Vector((0, 0, 0.035)) + Vector((0.03 * k, -0.02 * k, 0.0))) @ (Euler((tilt.x, tilt.y, TAU * age / 15.0 + k * 2.1), 'XYZ')).to_matrix().to_4x4() @ Matrix.Diagonal((1.0 + 0.12 * age * (k + 1) * 0.3, 1.0 + 0.12 * age * (k + 1) * 0.3, grow * (0.95 + 0.08 * k), 1.0))
            local = Mroot.inverted() @ desired
            loc, quat, scl = local.decompose()
            so.location = loc; so.rotation_mode = 'QUATERNION'; so.rotation_quaternion = quat; so.scale = scl
        else:
            so.location = (0, 0, 0); so.rotation_quaternion = (1, 0, 0, 0); so.scale = (0.001, 0.001, 0.001)
        so.keyframe_insert('location', frame=f); so.keyframe_insert('rotation_quaternion', frame=f); so.keyframe_insert('scale', frame=f)
    # smoke alpha
    a_sm = tr([(1, 0.0), (285, 0.0), (292, 0.045), (300, 0.085), (318, 0.095), (360, 0.080), (390, 0.060), (420, 0.048), (520, 0.038), (600, 0.032), (720, 0.028)], f, smooth=True)
    key_alpha('MAT_Torch_Smoke', f, a_sm)
    # dust drift & emission
    dust = bpy.data.objects.get('FX_Dust_Motes')
    if dust is not None:
        dust.rotation_mode = 'XYZ'
        dust.rotation_euler = (0.0, 0.0, t * 0.018)
        dust.location = (0.03 * math.sin(TAU * t / 9.0), 0.0, 0.02 * math.sin(TAU * t / 5.5 + 0.4) + tr([(1, 0.0), (576, 0.0), (640, 0.06), (720, 0.05)], f))
        dust.keyframe_insert('rotation_euler', frame=f); dust.keyframe_insert('location', frame=f)
    d_em = tr([(1, 0.55), (60, 0.8), (246, 0.6), (298, 0.35), (330, 0.6), (540, 0.8), (586, 1.0), (640, 2.2), (720, 2.0)], f)
    key_mat_input('MAT_Dust', 'Emission Strength', f, d_em)
    # ripples: slow dilation cycles
    rip = bpy.data.objects.get('FX_Ripples')
    if rip is not None:
        cyc = ((f - 1) % 96) / 96.0
        s = 0.55 + 0.75 * cyc
        rip.scale = (s, s, 1.0); rip.location = (0, 0, 0.0)
        rip.keyframe_insert('scale', frame=f)
    # shaft / fissure / spiral glow
    sh = tr([(1, 0.0), (540, 0.0), (576, 0.010), (618, 0.022), (645, 0.032), (668, 0.038), (700, 0.034), (720, 0.034)], f)
    key_alpha('MAT_Shaft', f, max(0.0, min(1.0, sh)))
    key_mat_input('MAT_Shaft', 'Emission Strength', f, tr([(1, 0.0), (560, 0.0), (618, 0.18), (668, 0.34), (720, 0.30)], f))
    key_mat_input('MAT_Shaft_Warm', 'Alpha' if False else 'Emission Strength', f, tr([(1, 0.4), (100, 0.55), (200, 0.45), (246, 0.3), (298, 0.05), (392, 0.0), (600, 0.0), (680, 0.25), (720, 0.25)], f))
    key_alpha('MAT_Shaft_Warm', f, tr([(1, 0.045), (100, 0.05), (200, 0.04), (246, 0.03), (300, 0.0), (720, 0.0)], f))
    fis = tr([(1, 0.15), (298, 0.15), (340, 0.5), (500, 0.42), (576, 0.55), (618, 2.2), (650, 4.5), (690, 4.0), (720, 4.0)], f)
    key_mat_input('MAT_Fissure_Glow', 'Emission Strength', f, fis)
    gold = tr([(1, 0.08), (298, 0.08), (340, 0.22), (500, 0.16), (600, 0.2), (630, 0.3), (640, 0.8), (655, 2.2), (668, 4.2), (686, 3.8), (720, 3.8)], f)
    key_mat_input('MAT_Jar_Spiral', 'Emission Strength', f, gold)
    # jar gold spot follows jar (parentless, keyed transform & energy)
    g = lights['gold']
    g.location = jl + Vector((0.0, -0.62, 0.42))
    aim = (jl + Vector((0.0, -0.02, 0.36))) - g.location
    g.rotation_mode = 'QUATERNION'; g.rotation_quaternion = aim.normalized().to_track_quat('-Z', 'Y')
    g.keyframe_insert('location', frame=f); g.keyframe_insert('rotation_quaternion', frame=f)
    ge = tr([(1, 0.0), (632, 0.0), (642, 22.0), (656, 55.0), (668, 88.0), (686, 78.0), (720, 78.0)], f)
    key_light_data(g, f, ge)
    # lights energies
    warm = (1.0 - smoothstep((f - 246) / 51.0)) if f >= 246 else 1.0
    if f >= 298: warm = 0.0
    flare = 1.0 + 0.95 * bump(f, 78.0, 16.0) + 0.10 * bump(f, 140.0, 18.0)
    flk = flicker(f)
    key_light_data(lights['key'], f, 185.0 * warm * flk * flare)
    key_light_data(lights['fill'], f, 55.0 * warm * (0.6 + 0.4 * flk) * (1.0 + 0.4 * bump(f, 78.0, 16.0)))
    key_light_data(lights['mural'], f, 420.0 * warm * (0.55 + 0.45 * flk) * (1.0 + 0.65 * bump(f, 78.0, 14.0)))
    key_light_data(lights['plinth'], f, warm * (24.0 + 10.0 * flk) + (1 - warm) * tr([(298, 0.0), (340, 5.0), (540, 4.0), (600, 8.0), (640, 10.0), (720, 10.0)], f))
    # embers glow: attached to torch head at KEYED light object location; parent embers light to anchor? We key location to world head each frame
    eml = lights['embers']
    head = butt + T * TORCH_HEAD_S
    eml.location = head + Vector((0.0, -0.02, 0.07)); eml.keyframe_insert('location', frame=f)
    if 298 <= f <= 389:
        ph = (f - 298) / 91.0
        pulse = 0.55 + 0.45 * math.sin(TAU * (f - 298) / 9.5) * (0.6 + 0.4 * math.sin(TAU * (f - 298) / 23.0))
        decay = (1.0 - smoothstep(ph)) ** 0.8
        e_en = 46.0 * pulse * decay
    else:
        e_en = 0.0
    key_light_data(eml, f, e_en)
    # cool rim rise after f298, hold through S03, stay in S04
    cool = smoothstep((f - 298) / 46.0)
    rim_boost = tr([(1, 0.0), (298, 0.0), (330, 1.0), (360, 1.15), (365, 1.05), (540, 1.05), (576, 0.95), (640, 1.1), (720, 1.1)], f)
    key_light_data(lights['rimA'], f, 190.0 * cool * rim_boost)
    key_light_data(lights['rimB'], f, 175.0 * cool * rim_boost)
    sky_e = tr([(1, 0.0), (315, 0.0), (345, 10.0), (360, 14.0), (540, 18.0), (576, 30.0), (605, 150.0), (640, 330.0), (668, 400.0), (700, 380.0), (720, 380.0)], f)
    key_light_data(lights['sky'], f, sky_e)
    sf = tr([(1, 0.0), (330, 0.0), (360, 8.0), (540, 12.0), (590, 28.0), (640, 58.0), (700, 55.0), (720, 55.0)], f)
    key_light_data(lights['skyfill'], f, sf)
    mc = tr([(1, 0.0), (300, 0.0), (345, 28.0), (540, 32.0), (590, 70.0), (640, 135.0), (720, 130.0)], f)
    key_light_data(lights['muralcool'], f, mc)

def key_visibility(ob, f, visible):
    ob.hide_render = (not visible); ob.hide_viewport = (not visible)
    ob.keyframe_insert('hide_render', frame=f); ob.keyframe_insert('hide_viewport', frame=f)

def bake_visibility(f, ctx):
    torch = ctx['torch']
    fl = torch['flame_root']; em = torch['embers']; sp = torch['specks']
    burn = f <= 297
    if f == 1 or f == 297 or f == 298:
        key_visibility(fl, f, burn)
        for co in fl.children: key_visibility(co, f, burn)
    if f == 1 or f == 297 or f == 298 or f == 389 or f == 390:
        key_visibility(em, f, 298 <= f <= 389)
        key_visibility(sp, f, burn)
    if f == 1 or f == 285 or f == 286:
        for so in torch['smoke']: key_visibility(so, f, f >= 286)


# ---------------------------------------------------------------------------
# Side / hover / search helper frames
# ---------------------------------------------------------------------------
def side_pose_world(rig, sfx):
    hs = rig.spec['hs']; S = rig.spec['S']
    if sfx == 'L':
        C = Vector((0.238, -0.032, 0.88)); d = Vector((0.04, -0.06, -0.995)); n = Vector((-1.0, 0.02, 0.06))
    else:
        C = Vector((-0.238, -0.032, 0.88)); d = Vector((-0.04, -0.06, -0.995)); n = Vector((1.0, 0.02, 0.06))
    return rframe(rig.A @ (C * S), rig.Arot @ d, rig.Arot @ n)

CURL_GUARD = {'index': (12, 16, 12), 'middle': (10, 14, 10), 'ring': (8, 12, 10), 'pinky': (6, 10, 8), 'thumb': (14, 16, 10)}
CURL_GUARD_SPREAD = {'index': (6, 10, 8), 'middle': (4, 8, 8), 'ring': (4, 8, 8), 'pinky': (4, 8, 8), 'thumb': (6, 10, 8)}
CURL_BELLY = {'index': (18, 26, 18), 'middle': (20, 28, 20), 'ring': (24, 30, 20), 'pinky': (28, 32, 22), 'thumb': (12, 16, 10)}
CURL_SHOULDER_REST = {'index': (18, 22, 16), 'middle': (20, 24, 18), 'ring': (24, 26, 18), 'pinky': (26, 28, 20), 'thumb': (10, 12, 8)}

def hover_frame_A(rigA, torch_state_fn, f):
    butt, T = torch_state_fn(f)
    H = butt + T * TORCH_HEAD_S
    wd = wind(f)
    off = Vector((0.135 + 0.008 * math.sin(TAU * (f - 1) / 24.0 * 1.7) * (0.4 + wd), -0.070 + 0.012 * wd, 0.020 + 0.018 * math.sin(TAU * (f - 1) / 24.0 * 1.3)))
    C = H + off
    n = (H + Vector((0, 0, 0.035)) - C).normalized()
    d = Vector((0.10 + 0.10 * wd, -0.06, 1.0)); d = (d - n * n.dot(d)).normalized()
    return rframe(C, d, n)

def a_right_search_keys(rigA, jar_l):
    g392 = torch_right_frame(rigA, 392)
    g398 = (g392[0] + Vector((-0.02, -0.015, 0.055)), g392[1], g392[2])
    cupF = a_right_cup(rigA, jar_l, 472)
    mid452 = rframe((-0.135, -0.13, 0.738), (0.70, -0.58, 0.10), (0.30, -0.15, -0.85))
    return [(392, g392), (398, g398), (408, rframe((-0.33, 0.0, 0.85), (0.42, -0.60, -0.15), (0.15, -0.45, -0.88))),
            (422, rframe((-0.27, -0.06, 0.80), (0.55, -0.60, 0.05), (0.25, -0.35, -0.90))),
            (438, rframe((-0.20, -0.095, 0.765), (0.62, -0.60, 0.08), (0.28, -0.25, -0.92))),
            (452, mid452), (462, lerp_frame(mid452, cupF, 0.35)), (468, lerp_frame(mid452, cupF, 0.78)), (472, cupF)]

def b_left_rise_frame(rigB, jar_l, f):
    side = side_pose_world(rigB, 'L')
    target = b_left_lower(rigB, jar_l, f)
    if f <= 510: return side
    s = smoothstep((f - 511) / 15.0)
    return lerp_frame(side, target, s)

def curl_cover_pressed(pr):
    base = CURL_DEF['cover']
    out = {}
    for fn in FINGER_NAMES:
        v = base[fn]
        k = 5.0 * pr
        if fn == 'thumb': k *= 0.5
        out[fn] = (v[0] + k * 0.55, v[1] + k, v[2] + k * 0.7)
    return out

def ar_shoulder_rest_local():
    C0 = Vector((0.172, -0.030, 1.237))
    n0 = Vector((0.10, -0.22, -0.97)).normalized()
    d0 = Vector((0.93, 0.33, -0.10)); d0.normalize()
    n0 = (n0 - d0 * d0.dot(n0)).normalized()
    return C0, d0, n0

def ar_shoulder_world(rigB, extra=0.0):
    C0, d0, n0 = ar_shoulder_rest_local()
    D = rigB.rigid_delta('upper_arm.L')
    R = D.to_3x3()
    p = rigB.A @ (D @ C0) + (rigB.Arot @ (R @ n0)) * (-extra)
    d = rigB.Arot @ (R @ d0); n = rigB.Arot @ (R @ n0)
    return rframe(p, d, n)

def ar_shoulder_extra(f):
    return tr([(676, 0.0012), (680, 0.0006), (684, -0.0002), (720, -0.0002)], f, smooth=True)

# ---------------------------------------------------------------------------
# Master bake
# ---------------------------------------------------------------------------
def animate_all(ctx):
    rigA = ctx['A']['rig']; rigB = ctx['B']['rig']; S_B = ctx['B']['S']
    torch = ctx['torch']; brush = ctx['brush']; jar = ctx['jar']; lights = ctx['lights']; cams = ctx['cameras']
    sideAL = side_pose_world(rigA, 'L'); sideAR = side_pose_world(rigA, 'R')
    sideBL = side_pose_world(rigB, 'L'); sideBR = side_pose_world(rigB, 'R')
    # prime forward-kinematics state so rigid_delta/world frames are valid before frame-1 hands are solved
    rigB.pose_dict(pose_B(rigB, 1, sideBL, sideBR, CURL['relax'], CURL['relax']))
    rigA.pose_dict(pose_A(rigA, 1, sideAL, sideAR, CURL['relax'], CURL['relax']))
    for f in range(1, NF + 1):
        jl = jar_loc(f)
        # ---------------- B hands ----------------
        if f <= 389:
            Mbr = brush_world(f, jl, rigB, S_B)
            bR = b_right_from_brush(Mbr, rigB, f); cbR = CURL['brush']
        elif f <= 452:
            touch = b_right_shoulder_touch(rigB, jl, 452)
            Mpk = pocket_brush_matrix(rigB, S_B)
            rel = b_right_from_brush(Mpk, rigB, 389)
            rel0 = (rel[0] + Vector((0.025, -0.02, 0.0)), rel[1], rel[2])
            base444 = rframe((0.12, -0.24, 0.95), (-0.82, -0.20, -0.54), (-0.30, -0.45, -0.84))
            keys = [(390, rel0), (397, rframe((0.17, -0.005, 0.89), (-0.42, -0.55, -0.72), (-0.12, -0.30, -0.95))),
                    (408, rframe((0.22, -0.10, 0.815), (-0.52, -0.62, -0.58), (0.05, -0.35, -0.935))),
                    (420, rframe((0.135, -0.185, 0.845), (-0.68, -0.45, -0.58), (0.08, -0.5, -0.86))),
                    (434, rframe((0.10, -0.215, 0.895), (-0.78, -0.30, -0.55), (-0.15, -0.55, -0.82))),
                    (444, base444), (448, lerp_frame(base444, touch, 0.55)), (450, lerp_frame(base444, touch, 0.82)), (452, touch)]
            bR = path_frames(keys, f)
            cbR = curl_blend(CURL['probing'], CURL['shoulder_grip'], smoothstep((f - 444) / 8.0)) if f > 444 else CURL['probing']
        elif f <= 477:
            touch = b_right_shoulder_touch(rigB, jl, 452)
            cov, pr = b_right_cover(rigB, rigA, jl, f)
            s = smoothstep((f - 452) / 26.0)
            bR = lerp_frame(touch, cov, s)
            cbR = curl_blend(CURL['shoulder_grip'], CURL['cover'], s)
        elif f <= 618:
            cov, pr = b_right_cover(rigB, rigA, jl, f)
            bR = cov; cbR = curl_cover_pressed(pr)
        elif f <= 648:
            cov, pr = b_right_cover(rigB, rigA, jl, f)
            neckF = b_right_neck(rigB, jl, f)
            s = smoothstep((f - 619) / 29.0)
            bR = lerp_frame(cov, neckF, s); cbR = curl_blend(CURL['cover'], CURL['neck_grip'], s)
        else:
            bR = b_right_neck(rigB, jl, f); cbR = CURL['neck_grip']
        # B left
        if f <= 358:
            bL = b_left_shoulder(rigB, jl, f)
            # subtle finger settle while resting on jar shoulder
            fl = 2.0 * math.sin((f - 1) * 0.06)
            cbL = curl('shoulder_grip', index=(fl, fl, fl * 0.5), middle=(fl, fl, fl * 0.5))
        elif f <= 372:
            start = b_left_shoulder(rigB, jl, 358)
            s = smoothstep((f - 358) / 14.0)
            bL = lerp_frame(start, sideBL, s); cbL = curl_blend(CURL['shoulder_grip'], CURL['relax'], s)
        elif f <= 525:
            bL = b_left_rise_frame(rigB, jl, f)
            s = smoothstep((f - 511) / 15.0)
            cbL = curl_blend(CURL['relax'], CURL['shoulder_grip'], s)
        else:
            bL = b_left_lower(rigB, jl, f)
            s2 = smoothstep((f - 620) / 60.0)
            cbL = curl_blend(CURL['shoulder_grip'], CURL['cup'], s2 * 0.6)
        # ---------------- B pose ----------------
        poseB = pose_B(rigB, f, bL, bR, cbL, cbR)
        rigB.pose_dict(poseB, frame=f, record=True)
        # ---------------- A hands ----------------
        if f <= 185:
            aL = sideAL; caL = CURL['relax']; guardmix = 0.0
        elif f <= 315:
            hv = hover_frame_A(rigA, torch_state, f)
            s_in = smoothstep((f - 186) / 25.0); s_out = smoothstep((f - 298) / 17.0)
            s = s_in * (1.0 - s_out)
            if s_in <= 0.0: aL = sideAL
            elif s_in >= 1.0 and s_out <= 0.0: aL = hv
            else:
                aL = lerp_frame(sideAL, hv, s_in) if s_out <= 0.0 else lerp_frame(hv, sideAL, s_out)
            guardmix = s
            if s >= 0.999:
                spread = smoothstep((f - 258) / 22.0)
                caL = curl_blend(CURL_GUARD, CURL_GUARD_SPREAD, spread * (1.0 - smoothstep((f - 285) / 14.0)))
            else:
                caL = curl_blend(CURL['relax'], CURL_GUARD, s_in * (1 - s_out))
        elif f <= 392:
            aL = sideAL; caL = CURL['relax']
        elif f <= 421:
            base421 = a_left_belly(rigA, jl, 480)
            approach = (base421[0] + (-base421[2]) * 0.007, base421[1], base421[2])
            keys = [(393, sideAL), (400, rframe((-0.30, -0.13, 1.00), (0.25, -0.45, 0.86), (0.65, 0.60, -0.35))),
                    (408, rframe((-0.245, -0.20, 0.955), (0.30, -0.35, 0.88), (0.60, 0.68, -0.35))),
                    (416, rframe((-0.185, -0.255, 0.925), (0.38, -0.22, 0.89), (0.52, 0.78, -0.30))), (421, approach)]
            aL = path_frames(keys, f)
            caL = curl_blend(CURL['probing'], CURL_BELLY, smoothstep((f - 414) / 8.0))
        elif f <= 630:
            aL = a_left_jar_frame(rigA, jl, f)
            base = curl_blend(CURL_BELLY, CURL['cup'], smoothstep((f - 576) / 45.0) * 0.45)
            # gentle finger stroke motion during f423-471
            if 423 <= f <= 471:
                wk = 3.0 * math.sin(TAU * (f - 423) / 24.0)
                caL = {fn: (base[fn][0] + wk * 0.4, base[fn][1] + wk * 0.6, base[fn][2] + wk * 0.4) for fn in FINGER_NAMES}
            else:
                caL = base
        else:
            start = a_left_belly(rigA, jl, 480)
            out = Vector((0.003, 0.0052, 0.0))  # along -n (outward from jar)
            F630 = start
            F631 = (start[0] + Vector((-start[2].x, -start[2].y, -start[2].z)) * 0.004, start[1], start[2])
            F636 = rframe((-0.275, -0.235, 0.985), (0.35, -0.80, 0.35), (0.10, -0.15, 0.98))
            F643 = rframe((-0.292, -0.110, 1.00), (0.10, -0.90, 0.28), (0.05, -0.2, 0.98))
            F650 = lerp_frame(F643, sideAL, 0.55)
            F657 = sideAL
            keys = [(631, F631), (636, F636), (643, F643), (650, F650), (657, F657)]
            aL = path_frames(keys, f)
            caL = curl_blend(curl_blend(CURL_BELLY, CURL['cup'], 0.27), CURL['relax'], smoothstep((f - 631) / 22.0))
        # A right
        if f <= 392:
            aR = torch_right_frame(rigA, f)
            caR = curl_blend(CURL['torch'], CURL['probing'], smoothstep((f - 388) / 4.0))
        elif f <= 471:
            keys = a_right_search_keys(rigA, jl)
            aR = path_frames(keys, f)
            caR = curl_blend(CURL['probing'], CURL['cup'], smoothstep((f - 445) / 27.0))
        elif f <= 652:
            aR = a_right_cup(rigA, jl, f)
            caR = curl('cup', index=(2.0 * math.sin((f - 472) * 0.07), 0, 0))
        else:
            cupF = a_right_cup(rigA, jl, 652)
            target = ar_shoulder_world(rigB, 0.0)
            lift = (target[0] - target[2] * 0.008, target[1], target[2])
            F656 = rframe(cupF[0] + Vector((-0.020, -0.015, 0.055)), (cupF[1].x, cupF[1].y, cupF[1].z + 0.20), (0.20, -0.08, 0.97))
            F662 = rframe((-0.055, -0.045, 0.885), (0.55, -0.55, 0.50), (0.12, 0.10, 0.985))
            F668 = lerp_frame(F662, (target[0] - target[2] * 0.070, target[1], target[2]), 0.55)
            F672 = (target[0] - target[2] * 0.026, target[1], target[2])
            F675 = (target[0] - target[2] * 0.003, target[1], target[2])
            if f >= 676:
                aR = ar_shoulder_world(rigB, ar_shoulder_extra(f))
            else:
                keys = [(652, cupF), (656, F656), (662, F662), (668, F668), (672, F672), (675, F675)]
                aR = path_frames(keys, f)
            caR = curl_blend(CURL['cup'], CURL_SHOULDER_REST, smoothstep((f - 652) / 16.0))
            if f >= 676:
                st = smoothstep((f - 676) / 8.0)
                caR = curl_blend(CURL_SHOULDER_REST, CURL['shoulder_grip'], st * 0.18)  # light settle curl
        # ---------------- A pose ----------------
        poseA = pose_A(rigA, f, aL, aR, caL, caR, shoulder_frame=(aR if f >= 676 else None), shoulder_settle=1.0)
        rigA.pose_dict(poseA, frame=f, record=True)
        # ---------------- props, fx, lights, cameras ----------------
        bake_stage(f, ctx, lights)
        bake_visibility(f, ctx)
        for which, cam in cams.items():
            if not cam['range'][0] <= f <= cam['range'][1]: continue
            pos, tgt = cam_state(which, f)
            cam['obj'].location = pos
            cam['obj'].rotation_mode = 'QUATERNION'
            cam['obj'].rotation_quaternion = (tgt - pos).to_track_quat('-Z', 'Y')
            cam['obj'].keyframe_insert('location', frame=f)
            cam['obj'].keyframe_insert('rotation_quaternion', frame=f)
    # write armature actions
    for rig, nm in ((rigA, 'ACT_CHR_A_RIG'), (rigB, 'ACT_CHR_B_RIG')):
        try:
            rig.write_action(nm)
        except Exception as e:
            print('WRITE_ACTION bulk failed, fallback:', repr(e))
            rig.obj.animation_data_clear()
            rig.write_action(nm, fallback=True)
    print('REACH A max L/R:', rigA.max_reach, 'clamps:', rigA.clamps)
    print('REACH B max L/R:', rigB.max_reach, 'clamps:', rigB.clamps)
    for nm, rg in (('A', rigA), ('B', rigB)):
        rl = rg.reach_log
        print('REACHLOG', nm, 'n=', len(rl), 'first=', rl[:3], 'last=', rl[-3:])
        print('REACHWORST', nm, sorted(rl, key=lambda z: -z[2])[:4])
        if rl:
            ss = sorted(set(x[0] for x in rl)); rr = []
            for f in ss:
                if not rr or f > rr[-1][1] + 1: rr.append([f, f])
                else: rr[-1][1] = f
            print('REACHLOG frames', nm, rr[:40])
    return {'A_max_reach': rigA.max_reach, 'A_clamps': rigA.clamps, 'B_max_reach': rigB.max_reach, 'B_clamps': rigB.clamps}
