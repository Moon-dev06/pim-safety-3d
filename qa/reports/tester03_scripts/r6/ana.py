# สรุปมาสก์: จำนวนพิกเซลเท่ากัน, กลุ่มใหญ่ (>=25 px หลังขยาย 5x5) ต่อภาพ
import json, sys, numpy as np, cv2
from PIL import Image
O='/home/claude/pim-3d/qa/reports/img/tester03_r6/zf_sweep'
pref = sys.argv[1] if len(sys.argv)>1 else ''
for l in open('/home/claude/pim-3d/qa/reports/tester03_scripts/r6/sweep.jsonl'):
    r=json.loads(l)
    if not r['name'].startswith(pref): continue
    if r['cnt']==0: print(r['name'],0); continue
    m=np.array(Image.open(f"{O}/{r['name']}_mask.png").convert('L'))>0
    md=cv2.dilate(m.astype(np.uint8),np.ones((5,5),np.uint8))
    n,lab,st,cen=cv2.connectedComponentsWithStats(md,8)
    big=[]
    for i in range(1,n):
        real=int(((lab==i)&m).sum())
        if real>=25: x,y,w,h,a=st[i]; big.append((real,[int(x),int(y),int(w),int(h)]))
    big.sort(reverse=True)
    print(r['name'], r['cnt'], 'big', len(big), big[:4])
