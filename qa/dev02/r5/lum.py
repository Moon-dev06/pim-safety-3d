import sys, os, numpy as np
from PIL import Image
dirs = sys.argv[1].split(','); cams = sys.argv[2].split(',')
def lum(p):
    a = np.asarray(Image.open(p).convert('RGB'), dtype=np.float32) / 255
    a = a[int(a.shape[0] * 0.45):]           # ครึ่งล่าง (พื้น/ตึก ไม่รวมท้องฟ้า)
    return (a @ [0.2126, 0.7152, 0.0722]).mean() * 255
print('cam'.ljust(12), ' '.join(d.split('/')[-1][:12].rjust(12) for d in dirs))
for c in cams:
    print(c.ljust(12), ' '.join(f'{lum(os.path.join(d, c + ".png")):12.1f}' for d in dirs))
