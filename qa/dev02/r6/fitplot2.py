import json,sys
sys.path.insert(0,'/home/claude/pim-3d/qa/dev02/r6')
import xform
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
xform.C_Y=float(sys.argv[1]); y0,y1=float(sys.argv[2]),float(sys.argv[3]); out=sys.argv[4]
xa,xb=(float(sys.argv[5]),float(sys.argv[6])) if len(sys.argv)>6 else (-120,140)
d=json.load(open('osm.json'))
B=json.load(open('/home/claude/pim-3d/qa/osm/muangthong_buildings.geojson'))
fig,ax=plt.subplots(figsize=(10,10*(y1-y0)/(xb-xa)))
for f in B['features']:
    g=f['geometry']; ring=g['coordinates'][0] if g['type']=='Polygon' else g['coordinates'][0][0]
    P=[xform.game(la,lo) for lo,la in ring]
    if any(xa<x<xb and y0<y<y1 for x,y in P):
        src=f['properties']['sources'][0]['dataset'][0]
        ax.fill([p[0] for p in P],[p[1] for p in P],color={'G':'#c9b29b','M':'#9bb2c9','O':'#9bc9a5'}[src],alpha=.8,lw=0)
for w in d['ways']:
    t=w['tags']; h=t.get('highway'); rw=t.get('railway')
    if not (h or rw): continue
    P=[xform.game(*p) for p in w['pts']]
    if not any(xa<x<xb and y0<y<y1 for x,y in P): continue
    c='g' if rw else {'primary':'r','primary_link':'m'}.get(h,'#777')
    ax.plot([p[0] for p in P],[p[1] for p in P],'-',color=c,lw=2.5 if rw else 1.2,alpha=.7)
import xml.etree.ElementTree as ET
for n in ET.parse('/home/claude/pim-3d/qa/osm/muangthong_uturn.osm').getroot().iter('node'):
    tags={tg.get('k'):tg.get('v') for tg in n.iter('tag')}
    if tags.get('highway') in ('traffic_signals','crossing'):
        x,y=xform.game(float(n.get('lat')),float(n.get('lon')))
        if xa<x<xb and y0<y<y1: ax.plot(x,y,'o' if tags['highway']=='crossing' else 's',color='b' if tags['highway']=='crossing' else 'orange',ms=5)
for x0,x1 in [(-7.5,4.5),(14,26)]:
    ax.add_patch(Rectangle((x0,y0),x1-x0,y1-y0,fill=False,ec='k',lw=.6,ls='--'))
ax.add_patch(Rectangle((2.5,y0),19.5,y1-y0,fill=True,fc='b',alpha=.07))
rects=[(-54,-10.1,-12,42,'shed yard'),(-50,-19,-11.5,41.5,'shed roof'),(-18.9,-11.9,-26.5,-12.5,'bikeshop'),(-24,-10.1,-66,-35.5,'old_row'),
 (-24,-10.1,-80,-66,'cafe'),(-24,-10.1,-92,-80,'gable'),(-22,-10.1,-98,-92,'yellow'),(-24,-10.1,-114,-98,'old_row2'),(-62,-34,-215,-185,'CONDO78m'),
 (46,62,-1,21,'TYREPLUS'),(36,52,-50,-32,'opp_old'),(39,57,-71,-57,'warehouse'),(28,40,-106,-84,'market'),(4.8,7.8,31.8,37.4,'booth'),
 (-60,-7.5,-35,-27,'soi32'),(26,70,12,24,'soi33'),(-30,-15,44,150,'L row 1-2fl'),(52,66,36,70,'R row'),(30,44,70,150,'R row'),(36,50,-210,-108,'R row')]
for x0,x1,ya,yb,nm in rects:
    if yb<y0 or ya>y1: continue
    ax.add_patch(Rectangle((x0,ya),x1-x0,yb-ya,fill=False,ec='r',lw=1.2)); ax.text(x0,ya,nm,fontsize=7,color='r')
ax.axhline(0,color='k',lw=.8); ax.axhspan(12,31,xmin=0,xmax=1,color='y',alpha=.12)
ax.set_xlim(xa,xb); ax.set_ylim(y0,y1); ax.set_aspect('equal'); ax.grid(True,lw=.3)
plt.savefig(out,dpi=80,bbox_inches='tight')
