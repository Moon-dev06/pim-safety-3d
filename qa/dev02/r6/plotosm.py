import json, math, sys
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
d=json.load(open('osm.json'))
LAT0,LON0=13.9009,100.5380
R=6378137.0
def en(lat,lon):
    return ((lon-LON0)*math.pi/180*R*math.cos(LAT0*math.pi/180),(lat-LAT0)*math.pi/180*R)
rad=float(sys.argv[1]) if len(sys.argv)>1 else 400
fig,ax=plt.subplots(figsize=(16,16))
B=json.load(open('/home/claude/pim-3d/qa/osm/muangthong_buildings.geojson'))
for f in B['features']:
    g=f['geometry']
    polys=g['coordinates'] if g['type']=='Polygon' else [p[0] for p in g['coordinates']]
    ring=polys[0]
    xy=[en(la,lo) for lo,la in ring]
    if any(abs(x)<rad and abs(y)<rad for x,y in xy):
        ax.fill([p[0] for p in xy],[p[1] for p in xy],color='#ccbbaa',lw=0)
col={'primary':'r','primary_link':'m','motorway':'b','motorway_link':'c','residential':'#888','service':'#bbb','secondary':'orange','tertiary':'y','unclassified':'#999'}
for w in d['ways']:
    t=w['tags']; h=t.get('highway'); rw=t.get('railway')
    xy=[en(*p) for p in w['pts']]
    if not any(abs(x)<rad and abs(y)<rad for x,y in xy): continue
    if rw: ax.plot([p[0] for p in xy],[p[1] for p in xy],'g-',lw=3,alpha=.6)
    elif h in col:
        ax.plot([p[0] for p in xy],[p[1] for p in xy],'-',color=col[h],lw=2 if h in('primary','primary_link','motorway') else 1)
        if h in ('primary','primary_link','motorway','motorway_link') or (h=='residential' and 'name' in t):
            m=xy[len(xy)//2]; ax.text(m[0],m[1],(t.get('lanes','')+' '+w['id'][-4:]+' '+(t.get('name:en','')[-12:] if h=='residential' else '')+('B' if t.get('bridge') else '')),fontsize=6)
ax.plot(0,0,'k*',ms=15)
ax.set_xlim(-rad,rad); ax.set_ylim(-rad,rad); ax.set_aspect('equal'); ax.grid(True)
plt.savefig(sys.argv[2] if len(sys.argv)>2 else 'osm_overview.png',dpi=90,bbox_inches='tight')
