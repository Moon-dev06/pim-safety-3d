# dev03 r2: รวมภาพก่อน/หลังเป็นแผ่นเทียบ (JPG) สำหรับรายงาน  usage: python3 make_sheets.py <before> <after> <orbit> <zf> <out>
import sys, os, glob
from PIL import Image, ImageDraw, ImageFont
B, A, O, Z, OUT = sys.argv[1:6]; os.makedirs(OUT, exist_ok=True)
try: F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 22)
except Exception: F = ImageFont.load_default()
def lab(im, t):
    d = ImageDraw.Draw(im); d.rectangle([0, 0, 12 + len(t) * 13, 32], fill=(0, 0, 0)); d.text((6, 4), t, fill=(255, 255, 0), font=F); return im
def pair(name, w=640, tag=None):
    b, a = f'{B}/{name}.png', f'{A}/{name}.png'
    ims = []
    for p, t in ((b, 'BEFORE'), (a, 'AFTER')):
        if os.path.exists(p):
            im = Image.open(p).convert('RGB'); im = im.resize((w, int(im.height * w / im.width))); ims.append(lab(im, t))
    if not ims: return
    G = Image.new('RGB', (w * len(ims), max(i.height for i in ims)), 'white')
    for k, im in enumerate(ims): G.paste(im, (k * w, 0))
    G.save(f'{OUT}/cmp_{tag or name}.jpg', quality=82)
for n in ['pov_y-120', 'pov_y-30', 'pov_stopped', 'pov_zoom', 'ext_front34', 'ext_side', 'ext_back34', 'ext_front', 'ext_rider_close', 'ext_top', 'ext_chase',
          'fall_pov', 'fall_ext', 'fall_ext2', 'choose', 'title', 'clipA_2', 'clipA_4', 'clipB_2', 'clipB_4', 'clipC_3', 'clipC_5', 'm844x390_pov', 'm844x390_choose']:
    pair(n)
for n in ['m390x844_pov', 'm390x844_choose']: pair(n, w=320)
for n in ['credits', 'm390x844_credits', 'm844x390_credits']:
    p = f'{A}/{n}.png'
    if os.path.exists(p): Image.open(p).convert('RGB').save(f'{OUT}/after_{n}.jpg', quality=85)
def grid(files, out, cols, w):
    ims = [Image.open(f).convert('RGB') for f in files if os.path.exists(f)]
    if not ims: return
    ims = [im.resize((w, int(im.height * w / im.width))) for im in ims]
    h = max(i.height for i in ims); rows = (len(ims) + cols - 1) // cols
    G = Image.new('RGB', (cols * w, rows * h), 'white')
    for k, im in enumerate(ims): G.paste(im, ((k % cols) * w, (k // cols) * h))
    G.save(out, quality=82)
grid(sorted(glob.glob(f'{O}/orb0_*.png')), f'{OUT}/orbit_ride.jpg', 4, 480)
grid(sorted(glob.glob(f'{O}/orb1_*.png')), f'{OUT}/orbit_footdown.jpg', 4, 480)
grid(sorted(glob.glob(f'{O}/z_*.png')), f'{OUT}/zoom_details.jpg', 3, 480)
grid(sorted(glob.glob(f'{Z}/z_*.png')), f'{OUT}/zfight_gauge_mirrors.jpg', 3, 480)
for k in ['A', 'B', 'C']:
    grid([f'{A}/clip{k}_{i}.png' for i in range(6)], f'{OUT}/after_clip{k}_seq.jpg', 3, 480)
print(sorted(os.listdir(OUT)))
