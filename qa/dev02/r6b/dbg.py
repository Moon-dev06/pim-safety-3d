import json,math,sys
sys.argv=['x']
src=open('/home/claude/pim-3d/qa/dev02/r6/v11_block.py',encoding='utf-8').read()
i=src.index('def _ccw_edges'); j=src.index('_placed = []',i)
exec(src[i:j])
d=json.load(open('/mnt/user-data/outputs/pim3d_render/osm_v11.json'))
for (x,y) in ((-246.21,-335.29),(197.98,160.16)):
    print('---')
    Bs=[B for B in d['buildings'] if min(p[0] for p in B['poly'])-6<x<max(p[0] for p in B['poly'])+6 and min(p[1] for p in B['poly'])-6<y<max(p[1] for p in B['poly'])+6]
    for B in Bs: print(B['id'],round(B['seed'],3),[tuple(round(c,2) for c in p) for p in B['poly']])
    for a in Bs:
        for b in Bs:
            if a is b: continue
            print(a['id'][:6],b['id'][:6],[round(v,3) for v in _same_wall(_ccw_edges([tuple(p) for p in a['poly']]),_ccw_edges([tuple(p) for p in b['poly']]))])
