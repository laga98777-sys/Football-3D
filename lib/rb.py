"""rb - realistic actors (Microsoft Rocketbox avatars, MIT licence) with motion-capture clips for f3d scenes.
Actors face -Y at heading 0, like f3d.Char. Clips are played through NLA strips (smooth cross-fades)."""
import bpy, os, json, math, glob
from mathutils import Vector, Quaternion, Matrix
import f3d
from f3d import key, interp, empty, show_between

LIB = None
CLIPS = {}
_loaded = False


def load(libdir):
    """Append all actors and actions from the asset blends (once per build)."""
    global LIB, CLIPS, _loaded
    LIB = libdir
    CLIPS = json.load(open(os.path.join(libdir, 'clips.json')))
    col = bpy.data.collections.get('rb_src') or bpy.data.collections.new('rb_src')
    if col.name not in [c.name for c in bpy.context.scene.collection.children]:
        bpy.context.scene.collection.children.link(col)
    for f in sorted(glob.glob(os.path.join(libdir, 'actors*.blend'))):
        with bpy.data.libraries.load(f, link=False) as (src, dst):
            dst.objects = [n for n in src.objects if n.startswith('ACT') and n not in bpy.data.objects]
        for o in dst.objects:
            if o is not None:
                col.objects.link(o)
    for f in sorted(glob.glob(os.path.join(libdir, 'anims*.blend'))):
        with bpy.data.libraries.load(f, link=False) as (src, dst):
            dst.actions = [n for n in src.actions if n not in bpy.data.actions]
    _loaded = True
    return col


def hide_sources():
    for lc in bpy.context.view_layer.layer_collection.children:
        if lc.name == 'rb_src':
            lc.exclude = True


class Actor:
    def __init__(self, name, actor, height=1.0, black=False):
        src = bpy.data.objects['ACT_' + actor]
        srcm = bpy.data.objects['ACTM_' + actor]
        self.name = name
        self.root = empty(name + '_root')
        self.root.rotation_mode = 'XYZ'
        arm = src.copy()
        arm.name = name + '_arm'
        f3d.COL.objects.link(arm)
        arm.parent = self.root
        arm.animation_data_clear()
        me = srcm.copy()
        me.name = name + '_mesh'
        f3d.COL.objects.link(me)
        me.parent = arm
        for md in me.modifiers:
            if md.type == 'ARMATURE':
                md.object = arm
        if black:
            me.data = me.data.copy()
            mk = f3d.mat('shadow_black', (0.012, 0.012, 0.016), rough=0.9)
            for i in range(len(me.data.materials)):
                me.data.materials[i] = mk
        self.arm, self.mesh = arm, me
        self.height = height
        self.origin = (0.0, 0.0)
        self.state = dict(x=0.0, y=0.0, heading=0.0)
        self.tracks = 0
        arm.animation_data_create()
        self.last_strip = None

    # ---- placement
    def show(self, f0, f1):
        with interp('CONSTANT'):
            key(self.root, 'scale', max(0, f0 - 1), (0.0001,) * 3)
            key(self.root, 'scale', f0, (self.height,) * 3)
            key(self.root, 'scale', f1, (0.0001,) * 3)

    def at(self, f, x=None, y=None, heading=None, z=0.0, kind='BEZIER'):
        st = self.state
        if x is not None: st['x'] = x
        if y is not None: st['y'] = y
        if heading is not None: st['heading'] = heading
        with interp(kind):
            key(self.root, 'location', f, (self.origin[0] + st['x'], self.origin[1] + st['y'], z))
            key(self.root, 'rotation_euler', f, (0, 0, st['heading']))

    # ---- clips
    def play(self, clip, f0, f1, offset=0, speed=1.0, blend=8, hold=True, loop=True):
        """Play a mocap clip between scene frames f0..f1 (cross-fades over `blend` frames from what was playing)."""
        act = bpy.data.actions['A_m_' + clip] if ('A_m_' + clip) in bpy.data.actions else bpy.data.actions['A_' + clip]
        info = CLIPS.get('m_' + clip) or CLIPS.get(clip)
        a0, a1 = info['start'] + offset, info['end']
        tr = self.arm.animation_data.nla_tracks.new()
        tr.name = '%02d_%s' % (self.tracks, clip)
        self.tracks += 1
        st = tr.strips.new(clip, int(f0), act)
        try:
            if st.action_slot is None and act.slots:
                st.action_slot = act.slots[0]
        except Exception:
            pass
        st.action_frame_start, st.action_frame_end = a0, a1
        st.scale = 1.0 / speed
        length = (a1 - a0) / speed
        if loop and (f1 - f0) > length:
            st.repeat = (f1 - f0) / length
        else:                                   # play once (or only the part that fits), then hold the last pose
            st.repeat = 1.0
            st.action_frame_end = min(a1, a0 + (f1 - f0) * speed)
        st.frame_start = f0
        st.use_auto_blend = False
        st.blend_in = blend if self.last_strip is not None else 0
        st.blend_out = 0
        st.extrapolation = 'HOLD_FORWARD' if hold else 'NOTHING'
        st.blend_type = 'REPLACE'
        self.last_strip = st
        return st

    def move(self, f0, f1, p0, p1, clip='walk_neutral_01', face=None, blend=8, offset=0, speed_lim=(0.72, 1.45)):
        """Travel p0->p1 with a locomotion clip; clip speed is matched to the travel speed so feet don't slide."""
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]
        dist = math.hypot(dx, dy)
        hd = math.atan2(dx, -dy) if face is None else face
        v = dist / max(1e-6, (f1 - f0) / f3d.FPS)
        cs = (CLIPS.get('m_' + clip) or {}).get('speed', 0) or v
        sp = min(speed_lim[1], max(speed_lim[0], v / cs))
        self.play(clip, f0, f1, speed=sp, blend=blend, offset=offset)
        self.at(f0, p0[0], p0[1], hd, kind='LINEAR')
        self.at(f1, p1[0], p1[1], hd, kind='LINEAR')
        return v, cs, sp

    # ---- helpers
    def bone(self, n):
        return self.arm.pose.bones['Bip01 ' + n]

    def holder(self, bone, name=None):
        """Empty that follows a bone in world space (metres, bone axes: +Y along the bone)."""
        h = empty((name or self.name) + '_h_' + bone.replace(' ', ''))
        for ct in ('COPY_LOCATION', 'COPY_ROTATION'):
            c = h.constraints.new(ct)
            c.target = self.arm
            c.subtarget = 'Bip01 ' + bone
        return h

    # ---- evaluated pose helpers
    def _ev(self, frame, fin=True):
        if fin:
            f3d.finalize()                   # constant keys (show/hide scale) must already be constant here
        bpy.context.scene.frame_set(int(frame))
        bpy.context.view_layer.update()

    def bone_world(self, n):
        """World matrix of a bone (location + rotation only) at the current frame."""
        M = self.arm.matrix_world @ self.bone(n).matrix
        return Matrix.LocRotScale(M.translation, M.to_quaternion(), (1, 1, 1))

    def grip(self, obj, bone, world_matrix, frame=None):
        """Put `obj` in `bone`'s grip so that it has `world_matrix` at `frame` (and then follows the bone)."""
        if frame is not None:
            self._ev(frame)
        h = self.holder(bone, obj.name)
        obj.parent = h
        obj.matrix_parent_inverse = Matrix.Identity(4)
        obj.matrix_basis = self.bone_world(bone).inverted() @ world_matrix
        return h

    def ear_matrix(self, side='R', length=0.20, out=0.016):
        """World matrix for a phone/handset lying along the cheek from the ear to the mouth (current frame).
        Returned axes: Y = long axis (ear -> mouth), -Z = towards the head."""
        H = self.bone_world('Head')              # head axes: X up, Y forward, Z to the actor's left
        sg = -1.0 if side == 'R' else 1.0
        ear = Vector((0.093, -0.035, sg * 0.100))
        mouth = Vector((0.040, 0.105, sg * 0.060))
        y = (mouth - ear).normalized()
        zout = Vector((0, 0, sg))
        zout = (zout - y * zout.dot(y)).normalized()
        x = y.cross(zout)
        c = ear + y * (length * 0.5 - 0.035) + zout * out
        L = Matrix((x, y, zout)).transposed().to_4x4()
        L.translation = c
        return H @ L

    def palm_matrix(self, side='R', frame_palm_to=None):
        """World matrix on the palm (current frame): Y along the fingers, Z out of the palm.
        Hand bone axes: X along the fingers, Z towards the thumb, +-Y is the palm normal."""
        Hm = self.bone_world('%s Hand' % side)
        sgn = 1.0 if side == 'L' else -1.0       # palm normal sign in hand space (checked on the phone clips)
        if frame_palm_to is not None:
            v = Hm.inverted() @ Vector(frame_palm_to)
            sgn = 1.0 if v.y > 0 else -1.0
        y = Vector((1, 0, 0)); z = Vector((0, sgn, 0)); x = y.cross(z)
        L = Matrix((x, y, z)).transposed().to_4x4()
        L.translation = Vector((0.075, sgn * 0.012, -0.005))
        return Hm @ L, sgn

    def reach(self, side, f0, f1, target, pole=(0, 0, -1), hand_dir=None, hand_up=None, ramp=0, step=1, curl=0.0):
        """Analytic two-bone IK baked to keys: the wrist follows target(frame) -> world point (or None = leave mocap).
        pole: world direction the elbow prefers. hand_dir / hand_up: world directions for the fingers / thumb side.
        ramp: frames over which the arm eases from its mocap pose into the reach."""
        from mathutils import Quaternion
        names = ['Bip01 %s UpperArm' % side, 'Bip01 %s Forearm' % side, 'Bip01 %s Hand' % side]
        ub, fb, hb = [self.arm.pose.bones[n] for n in names]
        REST = {n: self.arm.data.bones[n].matrix_local.copy() for n in names}
        par = ub.parent
        REST_P = self.arm.data.bones[par.name].matrix_local.copy()
        L1 = (REST[names[1]].translation - REST[names[0]].translation).length
        L2 = (REST[names[2]].translation - REST[names[1]].translation).length
        base = []
        frames = list(range(int(f0), int(f1) + 1, step))
        f3d.finalize()
        for fr in frames:                        # pass 1: mocap baseline (before any override keys exist)
            self._ev(fr, False)
            Ainv = self.arm.matrix_world.inverted()
            base.append((fr, Ainv.copy(), par.matrix.copy(), ub.matrix.copy(), fb.matrix.copy(), hb.matrix.copy(),
                         target(fr) if callable(target) else target))
        ad = self.arm.animation_data
        if ad.action is None:
            ad.action = bpy.data.actions.new(self.name + '_reach')
        for pb in (ub, fb, hb):
            pb.rotation_mode = 'QUATERNION'
        prev = {}
        curl_base = {}
        for k, (fr, Ainv, Mp, Mu, Mf, Mh, T) in enumerate(base):
            w = 1.0 if not ramp else min(1.0, (fr - f0) / float(ramp))
            w = w * w * (3 - 2 * w)
            S = Mu.translation
            Wm = Mh.translation                               # mocap wrist (armature space)
            Ta = (Ainv @ Vector(T)) if T is not None else Wm
            Ta = Wm.lerp(Ta, w)
            d = Ta - S
            dist = max(1e-4, min(d.length, (L1 + L2) * 0.995))
            dirv = d.normalized()
            Ta = S + dirv * dist
            a = (L1 * L1 - L2 * L2 + dist * dist) / (2 * dist)
            h = math.sqrt(max(0.0, L1 * L1 - a * a))
            P = (Ainv.to_3x3() @ Vector(pole)).normalized()
            perp = P - dirv * P.dot(dirv)
            perp = perp.normalized() if perp.length > 1e-4 else (Mf.translation - S).normalized()
            E = S + dirv * a + perp * h

            def aim(M, pos, to):
                """rotate M (armature-space pose matrix) minimally so its X axis points at `to`, placed at pos"""
                R = M.to_3x3().normalized()
                cur = (R @ Vector((1, 0, 0))).normalized()
                q = cur.rotation_difference((to - pos).normalized())
                Rn = q.to_matrix() @ R
                N = Rn.to_4x4(); N.translation = pos
                return N
            Nu = aim(Mu, S, E)
            # the forearm inherits the upper arm's change first, then aims at the wrist
            Mf2 = Nu @ (Mu.inverted() @ Mf)
            Nf = aim(Mf2, E, Ta)
            Mh2 = Nf @ (Mf.inverted() @ Mh)
            Nh = Mh2.copy(); Nh.translation = Ta
            if hand_dir is not None and w > 0:
                A3 = Ainv.to_3x3()
                x = (A3 @ Vector(hand_dir)).normalized()
                z = (A3 @ Vector(hand_up)).normalized()
                z = (z - x * z.dot(x)).normalized()
                y = z.cross(x)
                Rt = Matrix((x, y, z)).transposed()
                q = Mh2.to_quaternion().slerp(Rt.to_quaternion(), w)
                Nh = q.to_matrix().to_4x4(); Nh.translation = Ta
            if curl and k in (0, len(base) - 1) or (curl and ramp and fr == f0 + ramp):
                for fn in ('1', '11', '12', '2', '21', '22', '3', '31', '32', '4', '41', '42'):
                    fpb = self.arm.pose.bones.get('Bip01 %s Finger%s' % (side, fn))
                    if fpb is None:
                        continue
                    qb = curl_base.setdefault(fn, fpb.matrix_basis.to_quaternion())
                    fpb.rotation_mode = 'QUATERNION'
                    fpb.rotation_quaternion = qb @ Quaternion((0, 0, 1), curl * (0.0 if (ramp and k == 0) else 1.0))
                    fpb.keyframe_insert('rotation_quaternion', frame=fr)
            for pb, n, N, Mpar, Rpar in ((ub, names[0], Nu, Mp, REST_P), (fb, names[1], Nf, Nu, REST[names[0]]),
                                         (hb, names[2], Nh, Nf, REST[names[1]])):
                basis = (Rpar.inverted() @ REST[n]).inverted() @ (Mpar.inverted() @ N)
                q = basis.to_quaternion()
                if n in prev and prev[n].dot(q) < 0:
                    q.negate()
                prev[n] = q.copy()
                pb.rotation_quaternion = q
                pb.keyframe_insert('rotation_quaternion', frame=fr)

    def look(self, target, keys, bone='Head'):
        """Head turns toward target object. keys: [(frame, influence)]."""
        b = self.bone(bone)
        c = b.constraints.new('DAMPED_TRACK')
        c.target = target
        c.track_axis = 'TRACK_Y'
        for f, v in keys:
            c.influence = v
            c.keyframe_insert('influence', frame=f)
        return c
