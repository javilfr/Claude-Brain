"""The two hands that are printed on the cloth, taken from the same hands that lie on it: two tones, as a block cutter would leave them."""
import bpy, sys, os, numpy as np; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hand3 import *
from PIL import Image
T = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tex')
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene
P = {'flat': dict(f1=(2, 2, 2), f2=(-14, 2, -6), f3=(-16, 4, -4), f4=(-16, 4, -4), f5=(-12, 4, -2), spread=-3), 'point': POSES['point']}
for i, (n, p) in enumerate(P.items()):
    v, f, _ = hand(p, (i * 24, 0, 0), (0, 1, 0), (0, 0, 1), 'R'); me = bpy.data.meshes.new(n); me.from_pydata(v.tolist(), [], [list(map(int, t)) for t in f]); o = bpy.data.objects.new(n, me); S.collection.objects.link(o)
    m = o.modifiers.new('s', 'SUBSURF'); m.levels = m.render_levels = 2; me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
cam = bpy.data.cameras.new('c'); cam.type = 'ORTHO'; cam.ortho_scale = 48; co = bpy.data.objects.new('c', cam); co.location = (12, 7, 100); S.collection.objects.link(co); S.camera = co
l = bpy.data.lights.new('l', 'SUN'); l.energy = 3; lo = bpy.data.objects.new('l', l); lo.rotation_euler = (.35, -.95, 0); S.collection.objects.link(lo)
r = S.render; r.engine = 'CYCLES'; S.cycles.samples = 12; S.cycles.use_denoising = True; r.film_transparent = True; r.threads_mode = 'FIXED'; r.threads = 1; r.resolution_x = 1200; r.resolution_y = 600; r.filepath = T + '/hands.png'
S.view_settings.view_transform = 'Standard'; bpy.ops.render.render(write_still=True)
a = np.asarray(Image.open(T + '/hands.png').convert('RGBA')).astype(float) / 255
for i, n in enumerate(P):
    b = a[:, i * 600:i * 600 + 600]; y, x = np.where(b[..., 3] > .5); b = b[:y.min() + 330 if n == 'flat' else y.min() + 330]; print(n, b[..., 0][b[..., 3] > .5].mean())
    np.save(f'{T}/em_{n}.npy', np.stack([b[..., 0], b[..., 3]], -1)[y.min() - 4:, x.min() - 4:x.max() + 5])
