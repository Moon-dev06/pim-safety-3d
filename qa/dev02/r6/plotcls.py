import json,sys
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
d=json.load(open('osm_v11.json'))
y0,y1,xa,xb=[float(v) for v in sys.argv[1:5]]; out=sys.argv[5]
fig,ax=plt.subplots(figsize=(10,10*(y1-y0)/(xb-xa)))
C={'shop':'#d04040','row':'#d0a040','house':'#60a060','big':'#4060d0','tower':'#a040a0'}
for b in d['buildings']:
    P=b['poly']; ax.fill([p[0] for p in P],[p[1] for p in P],color=C[b['cls']],alpha=.35 if b['far'] else .8,lw=0)
for r in d['side_roads']:
    P=r['pts']; ax.plot([p[0] for p in P],[p[1] for p in P],'-',color='#555',lw=r['w']*72/((xb-xa)/10*72/10)/10)
for r in d['rail']:
    P=r['pts']; ax.plot([p[0] for p in P],[p[1] for p in P],'-',color='m',lw=2)
if d['station']:
    P=d['station']; ax.fill([p[0] for p in P],[p[1] for p in P],color='m',alpha=.3)
for x0,x1 in [(-7.5,4.5),(14,26)]: ax.add_patch(Rectangle((x0,y0),x1-x0,y1-y0,fc='#999',alpha=.3))
sys.path.insert(0,'.')
import prep_osm_keep
for r in prep_osm_keep.KEEP: ax.add_patch(Rectangle((r[0],r[2]),r[1]-r[0],r[3]-r[2],fill=False,ec='k',lw=1))
for m in d['mouths']: ax.plot(-9 if m['side']=='L' else 28, m['y'],'k>' if m['side']=='L' else 'k<')
ax.set_xlim(xa,xb); ax.set_ylim(y0,y1); ax.set_aspect('equal'); ax.grid(True,lw=.3)
plt.savefig(out,dpi=70,bbox_inches='tight')
