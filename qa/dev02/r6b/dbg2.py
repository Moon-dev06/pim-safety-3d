import json,math
src=open('/home/claude/pim-3d/qa/dev02/r6/v11_block.py',encoding='utf-8').read()
i=src.index('def _offset_poly'); j=src.index('def building_v11',i); exec(src[i:j])
i=src.index('def _ccw_edges'); j=src.index("print('BLD off max",i); 
OSMD={'buildings':json.load(open('/mnt/user-data/outputs/pim3d_render/osm_v11.json'))['buildings']}
exec(src[i:j])
for B in OSMD['buildings']:
    if B['id'][:6] in ('ebf71d','a445e9','f1b75b'):
        P=[tuple(p) for p in B['poly']]; Q=_offset_poly(P,B['off'])
        print(B['id'][:6],'off %.4f'%B['off'],[tuple(round(c,3) for c in q) for q in Q])
big=[B for B in OSMD['buildings'] if B['off']>0.1]
print(len(big)); 
for B in sorted(big,key=lambda b:b['dist'])[:8]: print(B['id'][:8],B['cls'],B['far'],'dist',B['dist'],'off %.3f'%B['off'], 'x', round(min(p[0] for p in B['poly']),1), round(max(p[0] for p in B['poly']),1))
