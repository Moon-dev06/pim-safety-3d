import xml.etree.ElementTree as ET, json, math, sys
OSM='/home/claude/pim-3d/qa/osm/muangthong_uturn.osm'
t=ET.parse(OSM).getroot()
nodes={n.get('id'):(float(n.get('lat')),float(n.get('lon'))) for n in t.iter('node')}
ways=[]
for w in t.iter('way'):
    tags={tg.get('k'):tg.get('v') for tg in w.iter('tag')}
    nds=[nd.get('ref') for nd in w.iter('nd')]
    ways.append(dict(id=w.get('id'),tags=tags,pts=[nodes[r] for r in nds if r in nodes],refs=nds))
rels=[]
for r in t.iter('relation'):
    tags={tg.get('k'):tg.get('v') for tg in r.iter('tag')}
    rels.append(dict(id=r.get('id'),tags=tags,mem=[(m.get('type'),m.get('ref'),m.get('role')) for m in r.iter('member')]))
json.dump(dict(ways=ways,rels=rels),open('osm.json','w'))
