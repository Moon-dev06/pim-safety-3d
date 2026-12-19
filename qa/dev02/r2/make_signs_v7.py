# dev02 r2: ป้ายตัวหนังสือธรรมดา (ไม่มีโลโก้) สำหรับ v7 -> real/*_v7.png
from PIL import Image, ImageDraw, ImageFont
R = '/mnt/user-data/outputs/pim3d_render/real/'
B = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
BI = '/usr/share/fonts/truetype/dejavu/DejaVuSans-BoldOblique.ttf'
def fit(d, text, font_path, box_w, box_h):
    s = box_h
    while s > 8:
        f = ImageFont.truetype(font_path, s); l, t, r, b = d.textbbox((0, 0), text, font=f)
        if r - l <= box_w and b - t <= box_h: return f, (l, t, r, b)
        s -= 2
    return f, d.textbbox((0, 0), text, font=f)
def center(d, text, font_path, x0, y0, x1, y1, fill, pad=0.12):
    w, h = x1 - x0, y1 - y0
    f, (l, t, r, b) = fit(d, text, font_path, int(w * (1 - 2 * pad)), int(h * (1 - 2 * pad)))
    d.text((x0 + (w - (r - l)) / 2 - l, y0 + (h - (b - t)) / 2 - t), text, font=f, fill=fill)
# ป้ายหลัก TYREPLUS: พื้นเขียว ชื่อร้านตัวขาว (ซ้าย) / แผ่น MICHELIN พื้นน้ำเงินตัวเหลือง + แผ่น BFGoodrich พื้นขาว (ขวา)
W, H = 3000, 550
im = Image.new('RGB', (W, H), (18, 150, 62)); d = ImageDraw.Draw(im)
center(d, 'TYREPLUS', BI, 120, 90, 1800, 430, (255, 255, 255), pad=0.02)
mx0, mx1 = 2000, 2880
d.rectangle((mx0, 70, mx1, 260), fill=(22, 52, 140)); center(d, 'MICHELIN', BI, mx0, 70, mx1, 260, (255, 222, 0), pad=0.10)
d.rectangle((mx0, 300, mx1, 470), fill=(250, 250, 250))
# BFGoodrich: วัดทั้งคำก่อน แล้ววาด BF (แดง) + Goodrich (น้ำเงินเข้ม) ให้อยู่ในกรอบทั้งหมด
f, (l, t, r, b) = fit(d, 'BFGoodrich', BI, int((mx1 - mx0) * 0.80), int(170 * 0.70))
x = mx0 + ((mx1 - mx0) - (r - l)) / 2 - l; y = 300 + (170 - (b - t)) / 2 - t
d.text((x, y), 'BF', font=f, fill=(200, 20, 30)); x += d.textlength('BF', font=f)
d.text((x, y), 'Goodrich', font=f, fill=(20, 40, 110))
assert x + d.textlength('Goodrich', font=f) <= mx1 - 20
im.save(R + 'tyreplus_fascia_v7.png')
# แถบล่างป้าย: เขียวเข้มเรียบ ช่องสี่เหลี่ยมสีเขียวอ่อน (ของจริงมีไอคอน/ตัวหนังสือที่อ่านไม่ออก -> ไม่ใส่ตัวหนังสือ)
im = Image.new('RGB', (3000, 140), (10, 95, 45)); d = ImageDraw.Draw(im)
for k in range(9):
    x0 = 80 + k * 200; d.rectangle((x0, 30, x0 + 150, 110), fill=(30, 140, 70))
im.save(R + 'tyreplus_band_v7.png')
# ป้อมตำรวจ: วงกลมน้ำเงินเรียบ ขอบขาว บนพื้นกระจกสีเข้ม (ไม่มีตราจริง)
im = Image.new('RGB', (256, 256), (14, 16, 20)); d = ImageDraw.Draw(im)
d.ellipse((18, 18, 238, 238), fill=(235, 235, 235)); d.ellipse((34, 34, 222, 222), fill=(30, 80, 170))
im.save(R + 'police_circle_v7.png')
print('ok')
