# dev03 r2: ปรับสีชุด Remy ให้ตรงแบบตัวละครหน้า 61 (R-14): เสื้อยืดขาว, กางเกงดำ (คงลายผ้า/รอยพับเดิม)
# usage: python3 -I remy_tex.py <dir with Remy_*.png> <outdir>
import sys, numpy as np
from PIL import Image
src, out = sys.argv[1], sys.argv[2]
def lum(a): return a[..., 0] * 0.299 + a[..., 1] * 0.587 + a[..., 2] * 0.114
t = np.asarray(Image.open(f'{src}/Remy_Top_Diffuse.png').convert('RGB')).astype(np.float32)
L = lum(t)
cloth = L > 45                      # เนื้อผ้าเทา (ขอบคอ/ชายเสื้อสีดำ < 45)
m = L[cloth].mean()
w = np.empty_like(t)
w[...] = (236 + (L - m) * 0.55)[..., None]          # ขาวอมเทาอ่อน คงลายผ้า
trim = ~cloth
w[trim] = (222 + (L[trim] - 30) * 0.4)[..., None]   # ขอบคอ/ชายเสื้อ: ขาวเหมือนตัวเสื้อ (ไม่ให้ดูเป็นปกเสื้อ R-39)
w[..., 2] += 2
Image.fromarray(np.clip(w, 0, 255).astype(np.uint8)).save(f'{out}/Remy_Top_Diffuse.png')
b = np.asarray(Image.open(f'{src}/Remy_Bottom_Diffuse.png').convert('RGB')).astype(np.float32)
L = lum(b); m = L[L > 40].mean()
d = np.empty_like(b); d[...] = (34 + (L - m) * 0.25)[..., None]
Image.fromarray(np.clip(d, 0, 255).astype(np.uint8)).save(f'{out}/Remy_Bottom_Diffuse.png')
print('top mean', m)
