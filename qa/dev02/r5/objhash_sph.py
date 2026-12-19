# สร้างฉากแล้วเขียน sha1 เรขาคณิต (world space) ของทุกวัตถุ mesh ตามลำดับ bpy.data.objects
import bpy, sys, os, json, hashlib, array
ARGS = sys.argv[sys.argv.index('--') + 1:]; OPT = dict(a.split('=', 1) for a in ARGS if '=' in a)
B = OPT['build']; OUTF = OPT['outf']
sys.argv = [sys.argv[0], '--', 'shots=none', 'save=0', 'env=/home/claude/render/env']
g = {'__name__': '__main__', '__file__': B}
exec(compile(open(B, encoding='utf-8').read(), B, 'exec'), g)
dg = bpy.context.evaluated_depsgraph_get()
res = []
for o in bpy.data.objects:
    if o.type not in ('MESH', 'CURVE') or not o.name.startswith('Sphere'): continue
    oe = o.evaluated_get(dg)
    try: me = oe.to_mesh()
    except Exception: continue
    if me is None: continue
    co = array.array('f', [0.0]) * (len(me.vertices) * 3); me.vertices.foreach_get('co', co)
    h = hashlib.sha1(co.tobytes()); h.update(array.array('f', [c for r in o.matrix_world for c in r]).tobytes())
    lv = array.array('i', [0]) * len(me.loops); me.loops.foreach_get('vertex_index', lv); h.update(lv.tobytes())
    mats = ','.join(m.name if m else '-' for m in o.data.materials) if hasattr(o.data, 'materials') else ''
    res.append([o.name, len(me.vertices), h.hexdigest()[:16], list(co)[:30], [list(r) for r in o.matrix_world], list(o.scale), list(o.rotation_euler), o.parent.name if o.parent else None, [round(v, 2) for v in o.matrix_world.translation], mats])
    oe.to_mesh_clear()
json.dump(res, open(OUTF, 'w'))
print('OBJHASH', len(res))
