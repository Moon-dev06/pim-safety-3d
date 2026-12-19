# dev03: ภาพมุมคนขี่ (POV) ตำแหน่งเดียวกับ tester03 (startY=-150, ขี่ไปข้างหน้า) ทั้ง 1280x720 และ 844x390
# + ภาพขยายคอแฮนด์ / กระจก  usage: python3 pov.py <tag>
from t03lib import *
from PIL import Image
tag = sys.argv[1] if len(sys.argv) > 1 else 'after'
SY = sys.argv[2] if len(sys.argv) > 2 else '-150'
D = f'{IMG}/pov_{tag}'

async def go(p):
    for vw, vh, mob in ((1280, 720, False), (844, 390, True)):
        t = T(p, query='startY=' + SY, vw=vw, vh=vh, mobile=mob)
        await t.open(); await t.ev(NOLOOP)
        await t.step(30)
        path = await gshot(t, f'{D}/pov_{vw}.png')
        im = Image.open(path)
        W, H = im.size
        # คอแฮนด์ (กลางล่างจอ) ขยาย 3 เท่า
        nb = (int(W * 0.40), int(H * 0.58), int(W * 0.60), int(H * 0.95))
        im.crop(nb).resize(((nb[2] - nb[0]) * 3, (nb[3] - nb[1]) * 3), Image.LANCZOS).save(f'{D}/neck_zoom3_{vw}.png')
        im.crop((0, int(H * 0.3), W, H)).save(f'{D}/bar_{vw}.png')
        print(vw, 'errs', t.errs[:3]); await t.close()

run(go)
