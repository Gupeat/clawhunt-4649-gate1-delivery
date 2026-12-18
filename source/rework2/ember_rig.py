"""EMBER Gate1: character skeleton spec + analytic FK/IK rig solver and action writer.
All rig data are in armature-local coords (metres). Pure-Blender / mathutils."""
import bpy, math
from mathutils import Vector, Matrix, Quaternion
from ember_lib import TAU, axes_matrix, smoothstep, lerp

LOC_BONES = ['root', 'pelvis', 'brow.L', 'brow.R', 'upper_lid.L', 'upper_lid.R', 'lower_lid.L', 'lower_lid.R',
             'eye_look', 'smile.L', 'smile.R', 'mouth_frown']
FINGER_NAMES = ['index', 'middle', 'ring', 'pinky', 'thumb']
FINGER_OFFSETS = {'index': 0.027, 'middle': 0.009, 'ring': -0.009, 'pinky': -0.026}
FINGER_SPLAY = {'index': 0.06, 'middle': 0.0, 'ring': -0.04, 'pinky': -0.10}
FINGER_LENGTHS = {'index': (0.030, 0.021, 0.017), 'middle': (0.033, 0.023, 0.018), 'ring': (0.030, 0.021, 0.017),
                  'pinky': (0.024, 0.017, 0.015)}
FINGER_RADII = {'index': 0.0095, 'middle': 0.0100, 'ring': 0.0095, 'pinky': 0.0085}
THUMB_LENGTHS = (0.030, 0.026, 0.020)
THUMB_RADII = (0.0128, 0.0115, 0.0098, 0.0085)
WRIST_FRAC = 0.046  # palm-centre offset along d_rest from wrist (x hand_scale)

def _rot_axis(axis, ang):
    return Matrix.Rotation(ang, 3, Vector(axis).normalized())

def skel_spec(S, shoulder_x):
    bones = []
    def add(name, parent, head, tail):
        bones.append({'name': name, 'parent': parent, 'head': Vector(head) * S, 'tail': Vector(tail) * S})
    add('root', None, (0, 0, 0), (0, 0, 0.2))
    add('pelvis', 'root', (0, 0, 0.90), (0, 0, 0.99))
    add('spine_01', 'pelvis', (0, 0, 0.99), (0, 0, 1.075))
    add('spine_02', 'spine_01', (0, 0, 1.075), (0, 0, 1.165))
    add('spine_03', 'spine_02', (0, 0, 1.165), (0, -0.004, 1.29))
    add('neck', 'spine_03', (0, 0.0, 1.305), (0, -0.006, 1.395))
    add('head', 'neck', (0, -0.006, 1.395), (0, 0.0, 1.65))
    add('jaw', 'head', (0, -0.035, 1.478), (0, -0.095, 1.445))
    for sfx, sx in (('L', 1), ('R', -1)):
        add('brow.' + sfx, 'head', (sx * 0.044, -0.100, 1.586), (sx * 0.056, -0.100, 1.588))
        add('upper_lid.' + sfx, 'head', (sx * 0.041, -0.094, 1.567), (sx * 0.053, -0.094, 1.569))
        add('lower_lid.' + sfx, 'head', (sx * 0.041, -0.094, 1.543), (sx * 0.051, -0.094, 1.543))
        add('smile.' + sfx, 'head', (sx * 0.026, -0.100, 1.485), (sx * 0.032, -0.100, 1.489))
    add('eye_look', 'head', (0, -0.098, 1.553), (0, -0.098, 1.565))
    add('mouth_frown', 'head', (0, -0.100, 1.484), (0, -0.100, 1.476))
    add('scarf_01', 'spine_03', (-0.048, -0.090, 1.31), (-0.072, -0.126, 1.20))
    add('scarf_02', 'scarf_01', (-0.072, -0.126, 1.20), (-0.060, -0.132, 1.075))
    spec = {'S': S, 'hs': S * 1.08, 'shoulder_x': shoulder_x, 'hands': {}, 'fingers': {}, 'arms': {}, 'legs': {}}
    for sfx, side in (('L', 1), ('R', -1)):
        add('clavicle.' + sfx, 'spine_03', (side * 0.035, 0, 1.285), (side * shoulder_x, 0, 1.295))
        shoulder = Vector((side * shoulder_x, 0.0, 1.295))
        # stylised longer reach chain: old shoulder->wrist (.535m) could not reach the jar front from either base;
        # both arm segments and all arm/hand geometry are generated from these rest vectors.
        ARM_EXT = 1.0  # rework1: natural anatomical proportions; no stretched limb geometry
        elbow = shoulder + Vector((side * 0.145, 0.01, -0.23)) * ARM_EXT
        wrist = elbow + Vector((side * 0.10, -0.04, -0.235)) * ARM_EXT
        add('upper_arm.' + sfx, 'clavicle.' + sfx, shoulder, elbow)
        add('forearm.' + sfx, 'upper_arm.' + sfx, elbow, wrist)
        add('hand.' + sfx, 'forearm.' + sfx, wrist, wrist + (wrist - elbow).normalized() * 0.085)
        hs_t = 1.08
        d = (wrist - elbow).normalized()
        n_raw = Vector((-side, 0, 0))
        n = (n_raw - d * d.dot(n_raw)).normalized()
        w = n.cross(d) if side > 0 else d.cross(n)
        S_s = lambda p: p * S
        spec['arms'][sfx] = {'shoulder': shoulder * S, 'elbow': elbow * S, 'wrist': wrist * S}
        spec['hands'][sfx] = {'wrist': wrist * S, 'd': d.copy(), 'n': n.copy(), 'w': w.copy(), 'hs': hs_t, 'side': side}
        spec['fingers'][sfx] = {}
        for fn in FINGER_NAMES:
            if fn != 'thumb':
                base = wrist + d * 0.076 * hs_t + w * (FINGER_OFFSETS[fn] * hs_t)
                k = Matrix.Rotation(side * FINGER_SPLAY[fn], 3, n) @ d
                lens = [l * hs_t for l in FINGER_LENGTHS[fn]]
                r0 = FINGER_RADII[fn] * hs_t
                radii = [r0, r0 * 0.90, r0 * 0.80, r0 * 0.68]
                axis = k.cross(-n).normalized()
            else:
                base = wrist + d * 0.030 * hs_t + w * (0.036 * hs_t) - n * (0.006 * hs_t)
                k = (d * 0.62 + w * 0.70 - n * 0.25).normalized()
                lens = [l * hs_t for l in THUMB_LENGTHS]
                radii = [r0 * hs_t for r0 in THUMB_RADII]
                axis = k.cross(-n).normalized()
            js = [base.copy()]
            for L in lens:
                js.append(js[-1] + k * L)
            parent = 'hand.' + sfx
            for i in range(3):
                bn = '%s_%02d.%s' % (fn, i + 1, sfx)
                add(bn, parent, js[i], js[i + 1])
                parent = bn
            spec['fingers'][sfx][fn] = {'joints': [j * S for j in js], 'radii': [r * S for r in radii], 'lens': [l * S for l in lens], 'dir': k.copy(), 'flex_axis': axis, 'bones': ['%s_%02d.%s' % (fn, i + 1, sfx) for i in range(3)]}
        hip = Vector((side * 0.095, 0.0, 0.885))
        knee = Vector((side * 0.105, -0.060, 0.500))
        ankle = Vector((side * 0.100, 0.005, 0.105))
        ball = Vector((side * 0.100, -0.115, 0.035))
        toe = Vector((side * 0.100, -0.185, 0.030))
        add('thigh.' + sfx, 'pelvis', hip, knee)
        add('shin.' + sfx, 'thigh.' + sfx, knee, ankle)
        add('foot.' + sfx, 'shin.' + sfx, ankle, ball)
        add('toe.' + sfx, 'foot.' + sfx, ball, toe)
        spec['legs'][sfx] = {'hip': hip * S, 'knee': knee * S, 'ankle': ankle * S, 'side': side}
    for b in bones:
        b['head'] = Vector(b['head']) * S
        b['tail'] = Vector(b['tail']) * S
    spec['bones'] = bones
    return spec

def build_armature(name, spec, coll):
    arm = bpy.data.armatures.new(name + '_data')
    obj = bpy.data.objects.new(name, arm)
    coll.objects.link(obj)
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    ebs = {}
    for b in spec['bones']:
        eb = arm.edit_bones.new(b['name'])
        eb.head = b['head']; eb.tail = b['tail']
        eb.roll = 0.0
        eb.use_deform = True
        ebs[b['name']] = eb
    for b in spec['bones']:
        if b['parent'] is not None:
            ebs[b['name']].parent = ebs[b['parent']]
            ebs[b['name']].use_connect = False
    bpy.ops.object.mode_set(mode='OBJECT')
    obj.select_set(False)
    for pb in obj.pose.bones:
        pb.rotation_mode = 'QUATERNION'
    return obj

class Rig:
    def __init__(self, obj, spec, char):
        self.obj = obj
        self.spec = spec
        self.char = char
        self.A = obj.matrix_world.copy()
        self.Ainv = self.A.inverted()
        self.Arot = self.A.to_3x3()
        self.ArotInv = self.Arot.transposed()
        self.order = [b['name'] for b in spec['bones']]
        self.parent = {b['name']: b['parent'] for b in spec['bones']}
        self.rest = {}
        self.R = {}
        for b in spec['bones']:
            bn = b['name']
            bl = obj.data.bones[bn]
            self.R[bn] = bl.matrix_local.to_3x3()
            self.rest[bn] = bl.matrix_local.translation.copy()
        self.rot_rec = {bn: [] for bn in self.order}
        self.loc_rec = {bn: [] for bn in LOC_BONES}
        self._prevq = {}
        self.max_reach = {'L': 0.0, 'R': 0.0}
        self.clamps = 0
        self.reach_log = []
        self.Q = {}; self.H = {}; self.basis_rot = {}; self.basis_loc = {}
        self.frame = 0

    def to_local_pt(self, p):
        return self.Ainv @ Vector(p)

    def to_local_vec(self, v):
        return self.ArotInv @ Vector(v)

    def to_world_pt(self, p):
        return self.A @ Vector(p)

    def to_world_vec(self, v):
        return self.Arot @ Vector(v)

    def current_world(self, bone):
        return self.A @ self.H[bone]

    def pose_dict(self, pose, frame=None, record=False):
        if frame is not None: self.frame = frame
        S = self.spec['S']; hs = self.spec['hs']
        rest = self.rest
        Q = {}; H = {}; D = {}
        order = self.order
        V0 = Vector((0, 0, 0))
        I3 = Matrix.Identity(3)
        Q['root'] = I3.copy()
        droot = Vector(pose.get('root_delta', (0, 0, 0)))
        D['root'] = droot.copy()
        H['root'] = rest['root'] + droot
        pp, prr, py = pose.get('pelvis', (0, 0, 0))
        Q['pelvis'] = Matrix.Rotation(math.radians(py), 3, 'Z') @ Matrix.Rotation(math.radians(prr), 3, 'Y') @ Matrix.Rotation(math.radians(pp), 3, 'X')
        dpel = Vector(pose.get('pelvis_delta', (0, 0, 0)))
        D['pelvis'] = droot + dpel
        H['pelvis'] = rest['pelvis'] + D['pelvis']
        spine = pose.get('spine', [(0, 0, 0)] * 3)
        if len(spine) == 3 and not isinstance(spine[0], (list, tuple)):
            spine = [spine, spine, spine]
        for i, sn in enumerate(('spine_01', 'spine_02', 'spine_03')):
            p, r, y = spine[i]
            local = Matrix.Rotation(math.radians(y), 3, 'Z') @ Matrix.Rotation(math.radians(r), 3, 'Y') @ Matrix.Rotation(math.radians(p), 3, 'X')
            par = self.parent[sn]
            Q[sn] = Q[par] @ local
            H[sn] = H[par] + Q[par] @ (rest[sn] - rest[par])
        for bn, key in (('neck', 'neck'), ('head', 'head')):
            p, r, y = pose.get(key, (0, 0, 0))
            par = self.parent[bn]
            local = Matrix.Rotation(math.radians(y), 3, 'Z') @ Matrix.Rotation(math.radians(r), 3, 'Y') @ Matrix.Rotation(math.radians(p), 3, 'X')
            Q[bn] = Q[par] @ local
            H[bn] = H[par] + Q[par] @ (rest[bn] - rest[par])
        # jaw
        par = 'head'
        Q['jaw'] = Q[par] @ Matrix.Rotation(math.radians(pose.get('jaw', 0.0)), 3, 'X')
        H['jaw'] = H[par] + Q[par] @ (rest['jaw'] - rest[par])
        # face expression bones: inherit head FK, add armature-space translation offsets
        expr = pose.get('expr', {})
        for bn in ('brow.L', 'brow.R', 'upper_lid.L', 'upper_lid.R', 'lower_lid.L', 'lower_lid.R', 'eye_look', 'smile.L', 'smile.R', 'mouth_frown'):
            par = 'head'
            Q[bn] = Q[par].copy()
            H[bn] = H[par] + Q[par] @ (rest[bn] - rest[par])
            d = Vector(expr.get(bn, V0))
            H[bn] = H[bn] + d
            D[bn] = d
        # scarf
        sc = pose.get('scarf', ((0, 0, 0), (0, 0, 0)))
        for i, bn in enumerate(('scarf_01', 'scarf_02')):
            par = self.parent[bn]
            p, r, y = sc[i]
            local = Matrix.Rotation(math.radians(y), 3, 'Z') @ Matrix.Rotation(math.radians(r), 3, 'Y') @ Matrix.Rotation(math.radians(p), 3, 'X')
            Q[bn] = Q[par] @ local
            H[bn] = H[par] + Q[par] @ (rest[bn] - rest[par])
        # clavicles
        clav = pose.get('clav', {})
        for sfx, side in (('L', 1), ('R', -1)):
            bn = 'clavicle.' + sfx
            par = 'spine_03'
            raise_d, prot = clav.get(sfx, (0.0, 0.0))
            local = Matrix.Rotation(math.radians(prot * -side), 3, 'Z') @ Matrix.Rotation(math.radians(-side * raise_d), 3, 'Y')
            Q[bn] = Q[par] @ local
            H[bn] = H[par] + Q[par] @ (rest[bn] - rest[par])
        # arms
        for bn in order:
            if bn.startswith('upper_arm.'):
                sfx = bn[-1]; side = 1 if sfx == 'L' else -1
                par = self.parent[bn]
                Q[bn] = Q[par].copy()
                H[bn] = H[par] + Q[par] @ (rest[bn] - rest[par])
        for sfx, side in (('L', 1), ('R', -1)):
            hs_id = pose.get('hands', {}).get(sfx)
            sh_b = 'upper_arm.' + sfx; el_b = 'forearm.' + sfx; ha_b = 'hand.' + sfx
            if hs_id is None:
                # relaxed default: rest pose chain
                par = self.parent[sh_b]
                Q[sh_b] = Q[par].copy(); H[sh_b] = H[par] + Q[par] @ (rest[sh_b] - rest[par])
                Q[el_b] = Q[sh_b].copy(); H[el_b] = H[sh_b] + Q[sh_b] @ (rest[el_b] - rest[sh_b])
                Q[ha_b] = Q[el_b].copy(); H[ha_b] = H[el_b] + Q[el_b] @ (rest[ha_b] - rest[el_b])
                continue
            S0 = H[sh_b]
            palm_w = Vector(hs_id['palm']); Dv_w = Vector(hs_id['d']); Nv_w = Vector(hs_id['n'])
            palm = self.to_local_pt(palm_w)
            Dv = self.to_local_vec(Dv_w).normalized()
            Nv = self.to_local_vec(Nv_w)
            Nv = (Nv - Dv * Dv.dot(Nv)).normalized()
            Wv = Dv.cross(Nv) if side < 0 else Nv.cross(Dv)
            M_t = axes_matrix(Dv, Nv, Wv)
            hr = self.spec['hands'][sfx]
            M_r = axes_matrix(hr['d'], hr['n'], hr['w'])
            Qh = M_t @ M_r.transposed()
            Wt = palm - Dv * (WRIST_FRAC * hs)
            E0 = self.spec['arms'][sfx]['elbow']; W0 = self.spec['arms'][sfx]['wrist']
            u_vec = E0 - S0; f_vec = W0 - E0
            S_rest = self.spec['arms'][sfx]['shoulder']
            l1 = (E0 - S_rest).length; l2 = (W0 - E0).length
            dv = Wt - S0; dist = dv.length
            maxd = 0.965 * (l1 + l2)
            reach = dist / (l1 + l2)
            if reach > self.max_reach[sfx]: self.max_reach[sfx] = reach
            if reach > 0.97:
                self.reach_log.append((self.frame, sfx, round(reach, 3), tuple(round(float(x), 3) for x in palm_w), tuple(round(float(x), 3) for x in (self.A @ S0)), round(l1 + l2, 3)))
            if dist > maxd:
                dv = dv * (maxd / dist); dist = maxd; self.clamps += 1
            dhat = dv.normalized() if dist > 1e-9 else Vector((0, 0, -1))
            cos_a = max(-1.0, min(1.0, (l1 * l1 + dist * dist - l2 * l2) / (2 * l1 * dist)))
            sin_a = math.sqrt(max(0.0, 1 - cos_a * cos_a))
            poles = pose.get('poles', {})
            if sfx in poles:
                pole = self.to_local_vec(poles[sfx])
            else:
                pole = Vector((side * 0.85, 0.30, -0.20)) + pose.get('pole_bias', {}).get(sfx, Vector((0, 0, 0)))
            perp = pole - dhat * pole.dot(dhat)
            if perp.length < 1e-6:
                perp = Vector((side, 0, 0)) - dhat * dhat.x * side
            perp.normalize()
            elbow = S0 + dhat * (l1 * cos_a) + perp * (l1 * sin_a)
            wrist = S0 + dv
            q_u = u_vec.normalized().rotation_difference((elbow - S0).normalized())
            q_f = f_vec.normalized().rotation_difference((wrist - elbow).normalized())
            Q[sh_b] = q_u.to_matrix(); Q[el_b] = q_f.to_matrix(); Q[ha_b] = Qh
            H[sh_b] = S0; H[el_b] = elbow; H[ha_b] = wrist
            # fingers
            fpose = pose.get('fingers', {}).get(sfx, {})
            wrist_rest = hr['wrist']
            for fn in FINGER_NAMES:
                fd = self.spec['fingers'][sfx][fn]
                flex = fpose.get(fn, (0.0, 0.0, 0.0))
                f1, f2, f3 = [math.radians(a) for a in flex]
                J = fd['joints']; ax = fd['flex_axis']
                b1, b2, b3 = fd['bones']
                Q[b1] = Qh @ Matrix.Rotation(f1, 3, ax)
                Q[b2] = Qh @ Matrix.Rotation(f1 + f2, 3, ax)
                Q[b3] = Qh @ Matrix.Rotation(f1 + f2 + f3, 3, ax)
                H[b1] = H[ha_b] + Qh @ (J[0] - wrist_rest)
                H[b2] = H[b1] + Q[b1] @ (J[1] - J[0])
                H[b3] = H[b2] + Q[b2] @ (J[2] - J[1])
        # legs
        for sfx, side in (('L', 1), ('R', -1)):
            lg = self.spec['legs'][sfx]
            hip = H['pelvis'] + Q['pelvis'] @ (lg['hip'] - rest['pelvis'])
            ankle = lg['ankle']
            K0 = lg['knee']
            l1 = (K0 - lg['hip']).length; l2 = (ankle - K0).length
            dv = ankle - hip; dist = dv.length
            maxd = (l1 + l2) * 0.999
            if dist > maxd:
                dv = dv * (maxd / dist); dist = maxd
            dhat = dv.normalized()
            cos_a = max(-1.0, min(1.0, (l1 * l1 + dist * dist - l2 * l2) / (2 * l1 * dist)))
            sin_a = math.sqrt(max(0.0, 1 - cos_a * cos_a))
            pole = Vector((side * 0.72, -1.0, 0.18))
            perp = pole - dhat * pole.dot(dhat); perp.normalize()
            knee = hip + dhat * (l1 * cos_a) + perp * (l1 * sin_a)
            tb = 'thigh.' + sfx; sb = 'shin.' + sfx; fb = 'foot.' + sfx; ob = 'toe.' + sfx
            Q[tb] = (K0 - lg['hip']).normalized().rotation_difference((knee - hip).normalized()).to_matrix()
            Q[sb] = (ankle - K0).normalized().rotation_difference((ankle - knee).normalized()).to_matrix()
            H[tb] = hip; H[sb] = knee
            Q[fb] = I3.copy(); Q[ob] = I3.copy()
            H[fb] = ankle; H[ob] = ankle + (rest[ob] - rest[fb])
        # bases & apply
        for bn in order:
            Rb = self.R[bn]; par = self.parent[bn]
            if par is None:
                br = Rb.transposed() @ Q[bn] @ Rb
                bl = Rb.transposed() @ D.get(bn, V0)
            else:
                Qp = Q[par]
                br = Rb.transposed() @ Qp.transposed() @ Q[bn] @ Rb
                bl = (Qp @ Rb).transposed() @ D.get(bn, V0)
            self.basis_rot[bn] = br; self.basis_loc[bn] = bl
            q = br.to_quaternion(); q.normalize()
            pq = self._prevq.get(bn)
            if pq is not None and pq.dot(q) < 0:
                q.negate()
            self._prevq[bn] = q.copy()
            if record:
                self.rot_rec[bn].append((q.w, q.x, q.y, q.z))
                if bn in LOC_BONES:
                    self.loc_rec[bn].append((bl.x, bl.y, bl.z))
            pb = self.obj.pose.bones[bn]
            pb.rotation_quaternion = q
            if bn in LOC_BONES:
                pb.location = bl
        self.Q = Q; self.H = H
        return Q, H

    def rigid_delta(self, bone):
        """4x4 armature-space rigid transform applied by posed bone to rest-attached points."""
        h = self.H[bone]; h0 = self.rest[bone]
        M = Matrix.Translation(h) @ self.Q[bone].to_4x4() @ Matrix.Translation(-h0)
        return M

    def world_matrix_of_rest_frame(self, bone, rest_frame_world=None):
        """World matrix of a frame rigidly attached at rest to bone (in armature space)."""
        if rest_frame_world is None:
            return self.A @ self.rigid_delta(bone) @ Matrix.Translation(self.rest[bone])
        return self.A @ self.rigid_delta(bone) @ self.Ainv @ rest_frame_world

    def write_action(self, name, fallback=False):
        n = len(self.rot_rec[self.order[0]])
        if fallback:
            self.obj.animation_data_clear()
            for fi in range(n):
                for bn in self.order:
                    pb = self.obj.pose.bones[bn]
                    pb.rotation_quaternion = self.rot_rec[bn][fi]
                    pb.keyframe_insert(data_path='rotation_quaternion', frame=fi + 1, group=bn)
                    if bn in LOC_BONES:
                        pb.location = self.loc_rec[bn][fi]
                        pb.keyframe_insert(data_path='location', frame=fi + 1, group=bn)
            act = self.obj.animation_data.action
            act.name = name
            return act
        act = bpy.data.actions.new(name)
        slot = act.slots.new(id_type='OBJECT', name=self.obj.name)
        layer = act.layers.new('Layer')
        strip = layer.strips.new(type='KEYFRAME')
        bag = strip.channelbag(slot, ensure=True)
        def add_fc(path, idx, vals):
            fc = bag.fcurves.new(path, index=idx)
            fc.keyframe_points.add(n)
            co = []
            for i, v in enumerate(vals):
                co.append(float(i + 1)); co.append(float(v))
            fc.keyframe_points.foreach_set('co', co)
            try:
                fc.keyframe_points.foreach_set('interpolation', [1] * n)
            except Exception:
                for kp in fc.keyframe_points:
                    kp.interpolation = 'LINEAR'
            fc.update()
        for bn in self.order:
            vals = self.rot_rec[bn]
            for idx in range(4):
                add_fc('pose.bones["%s"].rotation_quaternion' % bn, idx, [v[idx] for v in vals])
        for bn in LOC_BONES:
            vals = self.loc_rec[bn]
            for idx in range(3):
                add_fc('pose.bones["%s"].location' % bn, idx, [v[idx] for v in vals])
        ad = self.obj.animation_data_create()
        ad.action = act
        ad.action_slot = slot
        return act