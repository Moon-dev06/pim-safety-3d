# project pier centres (X=9.2, Y from v7 PIERS, Z=2.5) into each sv camera (hFOV 90, 4:3) -> % of width
import math
PIERS=[-188,-166,-128,-98,-68,-38,-8,34,52,82,112,142]
SHOT={'sv_forward': ((-4.2,-4.0,2.4),(-9.38,15.32,2.4)),'sv_65r':((-4.2,-65.0,2.4),(15.4,-68.5,2.8)),
 'sv_150':((-3.0,-150.0,2.4),(-2.0,-170.0,2.3)),'sv_65':((-4.2,-65.0,2.4),(-7.0,-85.0,3.4)),'sv_uturn':((-2.5,25.5,2.5),(17.5,27.5,2.2)),
 'sv_back':((-4.2,-4.0,2.4),(-17.06,-19.32,3.4))}
for n,(p,l) in SHOT.items():
    f=[l[i]-p[i] for i in range(3)]; fl=math.hypot(*f); f=[x/fl for x in f]
    r=[f[1],-f[0],0]; rl=math.hypot(*r); r=[x/rl for x in r]
    out=[]
    for Y in PIERS:
        d=[9.2-p[0],Y-p[1],2.5-p[2]]; z=sum(d[i]*f[i] for i in range(3)); x=sum(d[i]*r[i] for i in range(3))
        if z>0 and abs(x/z)<1: out.append(f'Y{Y}:{50+50*x/z:.1f}%')
    print(n, ' '.join(out))
# v8 U-turn middle pier (7.6, 20.7) r0.95
p,l=SHOT['sv_uturn']; f=[l[i]-p[i] for i in range(3)]; fl=math.hypot(*f); f=[x/fl for x in f]; r=[f[1],-f[0],0]; rl=math.hypot(*r); r=[x/rl for x in r]
for X,Y in [(7.6,20.7)]:
    d=[X-p[0],Y-p[1],2.5-p[2]]; z=sum(d[i]*f[i] for i in range(3)); x=sum(d[i]*r[i] for i in range(3)); print('sv_uturn UTURN_PIER', f'{50+50*x/z:.1f}%')
