"""The table as one sees it from the middle seat: what stands where, the one lamp, the camera. Writes the passes the brush paints from.
  OMP_NUM_THREADS=1 python3 scene.py <out folder> [scale of 390 x 844] [samples] [hide=kind,kind] [crop=x0,y0,x1,y1 in points]"""
import bpy, sys, os, math, numpy as np; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from things import *
from view import View
from scene_view import SEAT
def lights():
    W = bpy.data.worlds.new('w'); bpy.context.scene.world = W; W.use_nodes = True; b = W.node_tree.nodes['Background']; b.inputs[0].default_value = (.10, .11, .17, 1); b.inputs[1].default_value = .16
    def area(p, to, size, watt, col, spread=180):
        l = bpy.data.lights.new('l', 'AREA'); l.shape = 'DISK'; l.size = size; l.energy = watt; l.color = col; l.spread = math.radians(spread); o = bpy.data.objects.new('l', l); bpy.context.scene.collection.objects.link(o); o.location = p; o.rotation_euler = (Vector(to) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); return o
    area((-26, 44, 78), (0, 24, 0), 15, 19000, (1, .84, .64), 58)                                  # the lamp over the table, a little left
    area((-10, 20, 60), (0, 74, 22), 20, 1500, (1, .8, .62), 60)                                  # what the lamp leaves for the waistcoat
    area((55, -30, 60), (5, 15, 0), 50, 2400, (.55, .68, 1), 120)                                  # the room behind you, cool
def dealer():
    blk, cu = mat('coat', '#17131a', .8, sheen=.25, bump=(14, .3, 3)), mat('linen', '#fbf4e6', .8, bump=(20, .2, 2))
    arm(dict(hand3.POSES['rest'], spread=-1), (-8.7, 60.3, 3.3), (-.02, -1, -.27), (0, -.25, 1), 'R', OLIVE, (.02, 1, .42), .80, blk, cu, 'dealer', 4.2, .98, 1.0, 26, 3)
    arm('ease', (10.7, 59.9, 3.4), (.05, -1, -.27), (0, -.25, 1), 'L', OLIVE, (.0, 1, .42), .80, blk, cu, 'dealer', 4.2, .98, 1.0, 26, 7)
    v, f = [], []; n = 48
    for i in range(20):
        z = -6 + i * 3.2; rx, ry = 17 + 4.5 * (i / 19) ** 1.3, 10 + 2.5 * (i / 19)
        for j in range(n): a = 2 * math.pi * j / n; v.append((rx * math.cos(a), 84 + ry * math.sin(a), z))
    f = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(19) for j in range(n)]; obj('waistcoat', v, f, mat('waistcoat', '#5b2433', .7, sheen=.3), 'body', smooth=True)
def build():
    table(); wd = mat('floor', '#1a1114', .9); box('floor', 400, 400, 1, wd, 'room', at(0, 60, -75))
    tray(-.2, 60.6, ('cream', 'black', 'gold', 'green'), 9.4); sign(-14.4, 56.9, 7); discard(-13.7, 46.0, 2); shoe(16.0, 47.6, -4)
    card('K', -1.25, 47.0, 1.5); card('back', 5.5, 46.8, -1.2)
    card('10', -3.42, 25.0, 2.4); card('6', 3.2, 24.6, -2.8, z=.03)
    stack(0.1, 16.5, ('blue',) * 5 + ('cream',), 4)
    dealer()
    den, mus = mat('denim', '#33597f', .9, bump=(16, .5, 3), sheen=.3), mat('knit', '#d79a2f', .95, bump=(10, .5, 3), sheen=.5)
    arm('point', (2.2, -7.2, 6.0), (-.03, 1, -.24), (.12, .25, 1), 'R', LIGHT, (.25, -1, .2), .80, den, None, 'you', 3.0, .95, .8, 26, 5)
    coaster(8.35, -2.75, 2.76, 4.0, 20); tumbler(8.35, -2.75, 2.95, 2.8, 6.8, .55)
    arm(dict(f1=(6, 12, 12), f2=(2, 22, 12), f3=(4, 26, 14), f4=(7, 28, 14), f5=(10, 28, 14), spread=1.5), (17.2, 1.0, 5.9), (-1, .14, -.17), (-.2, 0, 1), 'L', DARK, (1, -.2, .12), .80, mus, None, 'friend', 2.2, 1.0, .5, 26, 9, ribs=True)
    days(11.4, 23.2, -6); book(-8.4, .9, 2.72, 9)
def camera(v):
    S = bpy.context.scene; c = bpy.data.cameras.new('c'); o = bpy.data.objects.new('c', c); S.collection.objects.link(o); S.camera = o; o.location = (0, -v.b, v.h); o.rotation_euler = (math.pi / 2 - v.p, 0, 0)
    c.sensor_fit = 'VERTICAL'; c.sensor_height = 100; c.lens = 100 * v.f / v.H; c.shift_y = (v.cy - v.H / 2) / v.H * 1.0; c.clip_start = 1; c.clip_end = 1000
def passes(out, scale, spp, crop=None):
    S = bpy.context.scene; r = S.render; r.engine = 'CYCLES'; C = S.cycles; C.samples = spp; C.use_adaptive_sampling = True; C.adaptive_threshold = .03; C.use_denoising = True; C.max_bounces = 10; C.transmission_bounces = 10; C.transparent_max_bounces = 16; C.diffuse_bounces = 3; C.glossy_bounces = 4; C.caustics_reflective = C.caustics_refractive = False; C.sample_clamp_indirect = 6
    r.threads_mode = 'FIXED'; r.threads = 1; r.resolution_x, r.resolution_y, r.resolution_percentage = round(390 * scale), round(844 * scale), 100; r.use_persistent_data = False
    if crop: r.use_border = True; r.use_crop_to_border = False; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = crop[0] / 390, crop[2] / 390, 1 - crop[3] / 844, 1 - crop[1] / 844
    V = S.view_layers[0]; V.use_pass_normal = V.use_pass_object_index = V.use_pass_position = True; V.cycles.denoising_store_passes = True
    r.image_settings.media_type = 'MULTI_LAYER_IMAGE' if hasattr(r.image_settings, 'media_type') else None; r.image_settings.file_format = 'OPEN_EXR_MULTILAYER'; r.image_settings.color_depth = '16'; r.image_settings.exr_codec = 'ZIP'; r.filepath = f'{out}/passes.exr'; bpy.ops.render.render(write_still=True)
    import json; json.dump(IDS, open(f'{out}/ids.json', 'w')); json.dump(LINES, open(f'{out}/lines.json', 'w'))
if __name__ == '__main__':
    A = [a for a in sys.argv[1:] if '=' not in a]; K = dict(a.split('=') for a in sys.argv[1:] if '=' in a); os.makedirs(A[0], exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True); build(); lights(); camera(SEAT)
    if 'lines' in K: import json; json.dump(LINES, open(f'{A[0]}/lines.json', 'w')); sys.exit()
    passes(A[0], float(A[1]) if len(A) > 1 else 1, int(A[2]) if len(A) > 2 else 24, [float(t) for t in K['crop'].split(',')] if 'crop' in K else None)
