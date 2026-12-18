"""EMBER - Gate 1 low-res preproduction scene builder (Blender 5.3.1, run headless).

Usage (through the shared serial wrapper):
  blender.exe -b --factory-startup --python build_scene.py -- [--out BA_4649_EMBER.blend]

Builds the whole stylized teaser from scratch: environment, mural, props, FX,
two rigged characters, lights, four cameras, markers and the 720-frame animation.
The saved .blend uses only built-in data and a project-relative output path.
"""
import bpy, sys, os, time, math, json
sys.dont_write_bytecode = True  # never leave __pycache__ (pyc embeds local paths) in delivery tree
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import ember_lib, ember_set, ember_rig, ember_chars, ember_anim
from ember_anim import BASE_A, YAW_A, BASE_B, YAW_B, cam_state

def parse_out():
    argv = sys.argv
    args = argv[argv.index('--') + 1:] if '--' in argv else []
    out = os.path.join(HERE, 'BA_4649_EMBER.blend')
    for i, a in enumerate(args):
        if a == '--out' and i + 1 < len(args):
            out = args[i + 1] if os.path.isabs(args[i + 1]) else os.path.join(HERE, args[i + 1])
    return os.path.normpath(out)

def setup_scene():
    sc = bpy.context.scene
    sc.name = 'EMBER_Gate1'
    sc.render.fps = 24; sc.render.fps_base = 1.0
    sc.frame_start = 1; sc.frame_end = 720; sc.frame_step = 1; sc.frame_current = 1
    sc.unit_settings.system = 'METRIC'; sc.unit_settings.scale_length = 1.0
    sc.render.engine = 'BLENDER_EEVEE'
    sc.render.resolution_x = 1920; sc.render.resolution_y = 1080; sc.render.resolution_percentage = 100
    sc.render.pixel_aspect_x = 1.0; sc.render.pixel_aspect_y = 1.0
    sc.render.film_transparent = False
    sc.render.image_settings.file_format = 'PNG'
    sc.render.image_settings.color_mode = 'RGB'
    sc.render.image_settings.color_depth = '16'
    sc.render.filepath = '//../08_preview/frames/ember_'
    sc.render.use_file_extension = True
    ee = sc.eevee
    for k, v in (('taa_render_samples', 32), ('use_gtao', True), ('use_shadows', True), ('use_raytracing', False), ('use_volumetric_shadows', False)):
        if hasattr(ee, k):
            try: setattr(ee, k, v)
            except Exception as e: print('eevee setting skipped', k, e)
    sc.view_settings.view_transform = 'AgX'
    for look in ('AgX - Medium High Contrast', 'Medium High Contrast', 'None'):
        try:
            sc.view_settings.look = look; break
        except Exception: pass
    sc.view_settings.exposure = 0.0; sc.view_settings.gamma = 1.0
    sc.display_settings.display_device = 'sRGB'
    w = bpy.data.worlds.new('WORLD_Cave_Ambient'); w.use_nodes = True
    bg = w.node_tree.nodes.get('Background')
    if bg:
        bg.inputs['Color'].default_value = (0.012, 0.016, 0.024, 1.0); bg.inputs['Strength'].default_value = 1.0
    sc.world = w
    return sc

def set_rig_pose_base(rig, base, yaw_deg):
    ob = rig.obj
    rig.Ainv_abs = None
    ob.location = Vector(base)
    ob.rotation_mode = 'XYZ'; ob.rotation_euler = (0.0, 0.0, math.radians(yaw_deg))
    bpy.context.view_layer.update()
    rig.A = ob.matrix_world.copy(); rig.Ainv = rig.A.inverted()
    rig.Arot = rig.A.to_3x3(); rig.ArotInv = rig.Arot.transposed()

def build_camera(name, lens, coll):
    cd = bpy.data.cameras.new(name + '_data'); cd.lens = lens; cd.sensor_width = 36.0; cd.sensor_fit = 'HORIZONTAL'
    cd.clip_start = 0.05; cd.clip_end = 120.0
    ob = bpy.data.objects.new(name, cd); coll.objects.link(ob); ob.rotation_mode = 'QUATERNION'
    return ob

def main():
    t0 = time.time()
    out = parse_out()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = setup_scene()
    root = sc.collection
    c_chars = ember_lib.link_collection('COL_CHARS', root)
    c_props = ember_lib.link_collection('COL_PROPS', root)
    c_env = ember_lib.link_collection('COL_ENV', root)
    c_lights = ember_lib.link_collection('COL_LIGHTS', root)
    c_cams = ember_lib.link_collection('COL_CAMERAS', root)
    c_fx = ember_lib.link_collection('COL_FX', root)
    ember_set.build_materials()
    print('[build] environment...'); env = ember_set.build_env(c_env, c_fx); print('[build] env done', round(time.time() - t0, 1), 's', flush=True)
    print('[build] props...'); jar = ember_set.build_jar(c_props); torch = ember_set.build_torch(c_props, c_fx); brush = ember_set.build_brush(c_props)
    print('[build] characters...'); A = ember_chars.build_character('A', c_chars); B = ember_chars.build_character('B', c_chars); print('[build] chars done', round(time.time() - t0, 1), 's', flush=True)
    set_rig_pose_base(A['rig'], BASE_A, YAW_A); set_rig_pose_base(B['rig'], BASE_B, YAW_B)
    lights = ember_anim.build_lights(c_lights)
    k = lights['key']; k.parent = torch['light_anchor']; k.matrix_parent_inverse = Matrix.Identity(4); k.location = (0.0, 0.0, 0.0)
    cams = {}
    for which, nm, lens, rng in (('S01', 'CAM_S01_WIDE', 32.0, (1, 180)), ('S02', 'CAM_S02_TORCH', 50.0, (181, 360)), ('S03', 'CAM_S03_HANDS', 45.0, (361, 540)), ('S04', 'CAM_S04_LIGHT', 35.0, (541, 720))):
        cam = build_camera(nm, lens, c_cams); cams[which] = {'obj': cam, 'range': rng}
        pos, tgt = cam_state(which, rng[0]); cam.location = pos; cam.rotation_quaternion = (tgt - pos).to_track_quat('-Z', 'Y')
    for which, mk, fr in (('S01', 'M_S01', 1), ('S02', 'M_S02', 181), ('S03', 'M_S03', 361), ('S04', 'M_S04', 541)):
        m = sc.timeline_markers.new(mk, frame=fr); m.camera = cams[which]['obj']
    sc.camera = cams['S01']['obj']
    ctx = {'A': A, 'B': B, 'jar': jar, 'torch': torch, 'brush': brush, 'lights': lights, 'cameras': cams, 'env': env}
    print('[build] animating 720 frames...', flush=True)
    stats = ember_anim.animate_all(ctx); print('[build] anim done', round(time.time() - t0, 1), 's', stats, flush=True)
    sc.frame_set(1); sc.camera = cams['S01']['obj']
    bpy.context.view_layer.update()
    os.makedirs(os.path.dirname(out), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=out, relative_remap=True, compress=False)
    # Gate-1 hygiene: an uncompressed .blend embeds the authoring machine's absolute path/home in FileGlobal/preferences.
    # Scrub those literals in place with equal-length neutral placeholders (file remains a valid .blend; no scene data touched).
    abs_out = os.path.abspath(out); proj_root = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')); home = os.path.expanduser('~')
    blob = open(abs_out, 'rb').read()
    for secret in {proj_root, proj_root.replace('\\', '/'), home, home.replace('\\', '/')}:
        raw = secret.encode('utf-8')
        if len(raw) >= 12:
            n = blob.count(raw)
            if n:
                blob = blob.replace(raw, b'REL_LOCAL_' + b'_' * (len(raw) - 10)); print('[build] scrubbed local path literal occurrences:', n, flush=True)
    with open(abs_out, 'wb') as fh: fh.write(blob)
    for stale in (abs_out + '1',):
        if os.path.exists(stale): os.remove(stale)
    summary = {'blend': os.path.basename(out), 'bytes': os.path.getsize(out), 'objects': len(bpy.data.objects), 'meshes': len(bpy.data.meshes), 'armatures': len(bpy.data.armatures), 'actions': len(bpy.data.actions), 'materials': len(bpy.data.materials), 'frames': [sc.frame_start, sc.frame_end], 'fps': sc.render.fps, 'seconds': round(time.time() - t0, 1), 'anim': stats}
    print('BUILD_SUMMARY ' + json.dumps(summary, default=str), flush=True)

if __name__ == '__main__':
    main()
