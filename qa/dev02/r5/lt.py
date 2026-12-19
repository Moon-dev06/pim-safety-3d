# dev02 r5: โหลด .blend แล้วปรับแสง (sun_el sun_az sun_e sky_s sky_clamp) + ขอบเงาถนน แล้วเรนเดอร์ผ่าน rcam
#   python3 lt.py -- load=x.blend out=dir cams=a,b sun_el=33 sun_e=6 sky_s=1.25
import bpy, sys, os, math
from mathutils import Vector, Euler
ARGS = sys.argv[sys.argv.index('--') + 1:]; OPT = dict(a.split('=', 1) for a in ARGS if '=' in a)
bpy.ops.wm.open_mainfile(filepath=OPT['load'])
sun = bpy.data.objects['Sun']
el = float(OPT.get('sun_el', 33)); az = float(OPT.get('sun_az', 110))
sun.rotation_euler = Euler((math.radians(90 - el), 0, math.radians(az)))
if 'sun_e' in OPT: sun.data.energy = float(OPT['sun_e'])
if 'sun_col' in OPT: sun.data.color = tuple(float(t) for t in OPT['sun_col'].split(','))
v = sun.rotation_euler.to_matrix() @ Vector((0, 0, -1)); k = v.x / -v.z
xl, xr = 2.3 + k * 10.55, 22.1 + k * 8.75
nt = bpy.context.scene.world.node_tree
for n in nt.nodes:
    if n.type == 'BACKGROUND' and abs(n.inputs[1].default_value - 0.9) > 1e-4 and 'sky_s' in OPT: n.inputs[1].default_value = float(OPT['sky_s'])
    if n.type == 'VECT_MATH' and n.operation == 'MINIMUM' and 'sky_clamp' in OPT: n.inputs[1].default_value = (float(OPT['sky_clamp']),) * 3
for m in bpy.data.materials:
    if m.name.startswith('asphalt_v10') and m.use_nodes:
        rs = [n for n in m.node_tree.nodes if n.type == 'MAP_RANGE']
        for r in rs:
            a0 = r.inputs['From Min'].default_value
            if a0 < 5: r.inputs['From Min'].default_value, r.inputs['From Max'].default_value = xl + 1, xl - 1
            else: r.inputs['From Min'].default_value, r.inputs['From Max'].default_value = xr - 1, xr + 1
if OPT.get('hidedeck') == '1':
    for o in bpy.data.objects:
        if o.name.split('.')[0] in ('deck_slab', 'girder', 'girder_f', 'parapet', 'parapet_lip', 'ext_deck', 'ext_parapet', 'ext_parapet2', 'pier_cap', 'ext_cap', 'deck', 'deck_fill') or o.name.startswith(('deck', 'girder', 'parapet')):
            o.visible_camera = False
print('LT el', el, 'az', az, 'E', sun.data.energy, 'shadow', round(xl, 2), round(xr, 2))
sys.argv = [sys.argv[0], '--'] + [a for a in ARGS if a.split('=')[0] in ('out', 'cams', 'res', 'samples', 'extra', 'ev', 'threads')]
exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'rcam.py')).read().replace("if 'load' in OPT:", "if False:"), 'rcam.py', 'exec'), {'__name__': '__main__'})
