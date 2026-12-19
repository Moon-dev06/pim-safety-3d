import sys
from PIL import Image, ImageStat
R={'sv_65r':{'deck':(.60,.10,.95,.27),'pier':(.475,.42,.525,.58),'road':(.30,.80,.70,.95)},
   'sv_uturn':{'deck':(.30,.12,.70,.28),'road':(.30,.62,.70,.80)}}
def m(path,box):
    im=Image.open(path).convert('L'); W,H=im.size
    return ImageStat.Stat(im.crop((int(box[0]*W),int(box[1]*H),int(box[2]*W),int(box[3]*H)))).mean[0]
for lab,fmt in [('real','/home/claude/pim-3d/qa/ref/streetview_{}.jpg'),('game_v6b','/home/claude/pim-3d/qa/reports/img/tester02/game_{}_960x720.png'),]+[(d,d+'/{}.png') for d in sys.argv[1:]]:
    print(lab, {n:{k:round(m(fmt.format(n),b)) for k,b in r.items()} for n,r in R.items()})
