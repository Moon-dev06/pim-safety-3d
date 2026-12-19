import sys, glob, os
from PIL import Image, ImageDraw
d, out, per = sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv)>3 else 6
fs = sorted(glob.glob(d+'/[0-9]*.png'))
for si in range(0, len(fs), per):
    grp = fs[si:si+per]; ims=[Image.open(f).convert('RGB') for f in grp]
    w = 640; h = int(ims[0].height*w/ims[0].width)
    S = Image.new('RGB', (w*2, (h+18)*((len(ims)+1)//2)), 'white'); dr = ImageDraw.Draw(S)
    for i,(f,im) in enumerate(zip(grp,ims)):
        x,y = (i%2)*w, (i//2)*(h+18); S.paste(im.resize((w,h)), (x,y+18)); dr.text((x+4,y+3), os.path.basename(f), fill='black')
    S.save(f'{out}_{si//per:02d}.jpg', quality=88)
