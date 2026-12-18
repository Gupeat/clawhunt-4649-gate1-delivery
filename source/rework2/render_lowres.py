"""EMBER - Gate 1 low-resolution proxy renderer (explicitly <=640x360, PNG RGB8).
Opens nothing and saves nothing: run with the saved .blend loaded:
  blender -b BA_4649_EMBER.blend --python render_lowres.py -- --mode stills|anim --outdir ../08_preview
Flags: --res 640 360 --samples 16 --step 1 --frames 1,78,... (stills)
"""
import bpy, sys, os, time, json
HERE = os.path.dirname(os.path.abspath(__file__))
def args():
    a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    d = {'mode': 'stills', 'outdir': os.path.normpath(os.path.join(HERE, '..', '08_preview')), 'frames': '', 'res': '640x360', 'samples': '16', 'step': '1', 'prefix': ''}
    i = 0
    while i < len(a):
        k = a[i].lstrip('-'); d[k] = a[i + 1]; i += 2
    return d
def main():
    A = args(); sc = bpy.context.scene
    try: w, h = [int(x) for x in A['res'].lower().split('x')]
    except Exception: w, h = 640, 360
    if w > 640 or h > 360:
        print('REFUSE: Gate1 proxies must be <=640x360'); sys.exit(3)
    sc.render.engine = 'BLENDER_EEVEE'
    sc.render.resolution_x = w; sc.render.resolution_y = h; sc.render.resolution_percentage = 100
    sc.render.pixel_aspect_x = 1.0; sc.render.pixel_aspect_y = 1.0
    sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGB'; sc.render.image_settings.color_depth = '8'
    sc.render.image_settings.compression = 85
    sc.render.film_transparent = False
    if hasattr(sc.render, 'use_stamp'): sc.render.use_stamp = False
    for k in ('use_stamp_date', 'use_stamp_render_time', 'use_stamp_filename', 'use_stamp_metadata', 'use_stamp_memory', 'use_stamp_hostname', 'use_stamp_camera', 'use_stamp_lens', 'use_stamp_scene', 'use_stamp_time', 'use_stamp_frame'):
        if hasattr(sc.render, k): setattr(sc.render, k, False)
    try: sc.eevee.taa_render_samples = int(A['samples'])
    except Exception as e: print('samples set failed', e)
    sc.view_settings.view_transform = 'AgX'
    outdir = os.path.normpath(os.path.join(HERE, A['outdir'])) if not os.path.isabs(A['outdir']) else A['outdir']
    os.makedirs(outdir, exist_ok=True)
    # confirm effective settings immediately before rendering
    rr = sc.render
    print('LOWRES_CONFIRM engine=%s res=%dx%d pct=%d mode=%s format=%s depth=%s fps=%s/%s samples=%s frames=%d..%d' % (sc.render.engine, rr.resolution_x, rr.resolution_y, rr.resolution_percentage, sc.render.image_settings.color_mode, sc.render.image_settings.file_format, sc.render.image_settings.color_depth, rr.fps, rr.fps_base, getattr(sc.eevee, 'taa_render_samples', '?'), sc.frame_start, sc.frame_end), flush=True)
    assert rr.resolution_x <= 640 and rr.resolution_y <= 360 and rr.image_settings.color_depth == '8'
    cam_for = [(1, 180, 'CAM_S01_WIDE'), (181, 360, 'CAM_S02_TORCH'), (361, 540, 'CAM_S03_HANDS'), (541, 720, 'CAM_S04_LIGHT')]
    if A['mode'] == 'stills':
        frames = [int(x) for x in A['frames'].split(',') if x.strip()] if A['frames'] else [1, 78, 91, 180, 181, 271, 298, 360, 361, 451, 479, 540, 541, 631, 668, 720]
        for f in frames:
            t0 = time.time(); sc.frame_set(f)
            for a, b, nm in cam_for:
                if a <= f <= b: sc.camera = bpy.data.objects[nm]
            sc.render.filepath = os.path.join(outdir, 'still_f%04d.png' % f)
            bpy.ops.render.render(write_still=True)
            print('RENDERED still f%04d cam=%s in %.2fs %s' % (f, sc.camera.name, time.time() - t0, os.path.basename(sc.render.filepath)), flush=True)
    else:
        f0 = int(A.get('start', 1)); f1 = int(A.get('end', 720)); step = max(1, int(A['step']))
        os.makedirs(outdir, exist_ok=True); t00 = time.time(); n = 0
        for f in range(f0, f1 + 1, step):
            t0 = time.time(); sc.frame_set(f)
            for a, b, nm in cam_for:
                if a <= f <= b: sc.camera = bpy.data.objects[nm]
            sc.render.filepath = os.path.join(outdir, 'anim_%04d.png' % f)
            bpy.ops.render.render(write_still=True); n += 1
            if n <= 3 or n % 20 == 0: print('RENDERED anim f%04d in %.2fs (elapsed %.1fs)' % (f, time.time() - t0, time.time() - t00), flush=True)
        print('ANIM_RENDER_DONE frames=%d elapsed=%.1fs' % (n, time.time() - t00), flush=True)
    if A.get('qa', '0') == '1':
        # Optional same-slot gate evidence: run the independent true-mesh checker on the unmodified loaded scene.
        import runpy
        qa_path = os.path.normpath(os.path.join(HERE, '..', '..', 'artifacts', 'qa', 'qa_true_mesh.py'))
        runpy.run_path(qa_path, run_name='__main__')
if __name__ == '__main__': main()
