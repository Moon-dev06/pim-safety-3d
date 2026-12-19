# overlay: ภาพ + มาสก์ความลึกเท่ากัน (แดง ขยาย 2px) ; usage: ov.py dir name [name...] -> dir/ov_<name>.jpg
import sys, numpy as np
from PIL import Image, ImageFilter
d=sys.argv[1]
for n in sys.argv[2:]:
    im=Image.open(f'{d}/{n}.jpg').convert('RGB'); a=np.array(im).astype(float)
    try: m=Image.open(f'{d}/{n}_mask.png').convert('L').filter(ImageFilter.MaxFilter(5)); m=np.array(m)>0
    except FileNotFoundError: m=np.zeros(a.shape[:2],bool)
    a[m]=a[m]*0.3+np.array([255,0,0])*0.7
    Image.fromarray(a.astype(np.uint8)).save(f'{d}/ov_{n}.jpg',quality=88)
