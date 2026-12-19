from PIL import Image, ImageStat
R={'sv_65r':{'deck':(.60,.10,.95,.27),'pier':(.475,.42,.525,.58),'road':(.30,.80,.70,.95)},
   'sv_uturn':{'deck':(.30,.12,.70,.28),'road':(.30,.62,.70,.80)}}
def m(path,box):
    im=Image.open(path).convert('L'); W,H=im.size
    return ImageStat.Stat(im.crop((int(box[0]*W),int(box[1]*H),int(box[2]*W),int(box[3]*H)))).mean[0]
for lab,fmt in [('real','/home/claude/pim-3d/qa/ref/streetview_{}.jpg'),('game_r1_v6b','/home/claude/pim-3d/qa/reports/img/tester02/game_{}_960x720.png'),('game_r2_v7','/home/claude/pim-3d/qa/reports/img/tester02_r2/game_{}_960x720.png'),('game_r3_v8','/home/claude/pim-3d/qa/reports/img/tester02_r3/game_{}_960x720.png')]:
    print(lab, {n:{k:round(m(fmt.format(n),b)) for k,b in r.items()} for n,r in R.items()})
print('--- set B (tester02 r2 boxes; pier box per image on trunk)')
B={'real':{'sv_65r':{'deck':(.62,.14,.92,.24),'pier':(.48,.30,.54,.52)},'sv_uturn':{'deck':(.35,.15,.65,.25)}},
   'game':{'sv_65r':{'deck':(.62,.14,.92,.24),'pier':(.48,.45,.55,.62)},'sv_uturn':{'deck':(.35,.15,.65,.25)}}}
for lab,fmt,k in [('real','/home/claude/pim-3d/qa/ref/streetview_{}.jpg','real'),('game_r1_v6b','/home/claude/pim-3d/qa/reports/img/tester02/game_{}_960x720.png','game'),('game_r2_v7','/home/claude/pim-3d/qa/reports/img/tester02_r2/game_{}_960x720.png','game'),('game_r3_v8','/home/claude/pim-3d/qa/reports/img/tester02_r3/game_{}_960x720.png','game')]:
    print(lab, {n:{kk:round(m(fmt.format(n),b)) for kk,b in r.items()} for n,r in B[k].items()})
