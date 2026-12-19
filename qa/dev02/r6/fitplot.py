import json,sys,math
sys.path.insert(0,'.')
from frame import *
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
DX=float(sys.argv[1]); DY=float(sys.argv[2]); y0,y1=float(sys.argv[3]),float(sys.argv[4]); out=sys.argv[5]
d=json.load(open('osm.json'))
B=json.load(open('/home/claude/pim-3d/qa/osm/muangthong_buildings.geojson'))
fig,ax=plt.subplots(figsize=(10,(y1-y0)/14))
for f in B['features']:
    g=f['geometry']; ring=g['coordinates'][0] if g['type']=='Polygon' else g['coordinates'][0][0]
    P=[xy(la,lo) for lo,la in ring]; P=[(x+DX,y+DY) for x,y in P]
    if any(-120<x<140 and y0<y<y1 for x,y in P):
        src=f['properties']['sources'][0]['dataset'][0]
        ax.fill([p[0] for p in P],[p[1] for p in P],color={'G':'#c9b29b','M':'#9bb2c9','O':'#9bc9a5'}[src],alpha=.8,lw=0)
for w in d['ways']:
    t=w['tags']; h=t.get('highway'); rw=t.get('railway')
    if not (h or rw): continue
    P=[xy(*p) for p in w['pts']]; P=[(x+DX,y+DY) for x,y in P]
    if not any(-120<x<140 and y0<y<y1 for x,y in P): continue
    c='g' if rw else {'primary':'r','primary_link':'m'}.get(h,'#777')
    ax.plot([p[0] for p in P],[p[1] for p in P],'-',color=c,lw=2.5 if rw else 1.2,alpha=.7)
# game layout
G=[(-7.5,4.5,'k'),(14,26,'k')]
for x0,x1,c in G:
    ax.add_patch(Rectangle((x0,y0),x1-x0,y1-y0,fill=False,ec='k',lw=.6,ls='--'))
ax.add_patch(Rectangle((2.5,y0),19.5,y1-y0,fill=True,fc='b',alpha=.07))
rects=[(-54,-10.1,-12,42,'shed yard'),(-50,-19,-11.5,41.5,'shed roof'),(-18.9,-11.9,-26.5,-12.5,'bikeshop'),(-24,-10.1,-66,-35.5,'old_row'),
 (-24,-10.1,-80,-66,'cafe'),(-24,-10.1,-92,-80,'gable'),(-22,-10.1,-98,-92,'yellow'),(-24,-10.1,-114,-98,'old_row2'),(-62,-34,-215,-185,'CONDO78m'),
 (46,62,-1,21,'TYREPLUS'),(36,52,-50,-32,'opp_old'),(39,57,-71,-57,'warehouse'),(28,40,-106,-84,'market'),(4.8,7.8,31.8,37.4,'booth'),
 (-60,-7.5,-35,-27,'soi32'),(26,70,12,24,'soi33'),(-30,-15,44,150,'L row 1-2fl'),(52,66,36,70,'R row'),(30,44,70,150,'R row'),(36,50,-210,-108,'R row')]
for x0,x1,ya,yb,nm in rects:
    if yb<y0 or ya>y1: continue
    ax.add_patch(Rectangle((x0,ya),x1-x0,yb-ya,fill=False,ec='r',lw=1.2)); ax.text(x0,ya,nm,fontsize=6,color='r')
ax.axhline(0,color='k',lw=.8); ax.axhspan(12,31,color='y',alpha=.15)
ax.set_xlim(-120,140); ax.set_ylim(y0,y1); ax.set_aspect('equal'); ax.grid(True,lw=.3)
plt.savefig(out,dpi=80,bbox_inches='tight')
