import sys, numpy as np
from PIL import Image
D = '/home/claude/pim-3d/qa/dev02/r3/'
lut_d = np.array(Image.open(D + 'agx_lut.png').convert('L'))[0].astype(float); lut_l = np.load(D + 'agx_lin.npy')
def tolin(v): return np.interp(v, lut_d, lut_l)
def todisp(x): return float(np.interp(x, lut_l, lut_d))
A = {'sv_65r': {'deck': (.60, .10, .95, .27), 'pier': (.475, .42, .525, .58), 'road': (.30, .80, .70, .95)},
     'sv_uturn': {'deck': (.30, .12, .70, .28), 'road': (.30, .62, .70, .80)}}
B = {'sv_65r': {'deck': (.62, .14, .92, .24), 'pier': (.48, .45, .55, .62)}, 'sv_uturn': {'deck': (.35, .15, .65, .25)}}
GAME7 = {('A', 'sv_65r', 'deck'): 75, ('A', 'sv_65r', 'pier'): 99, ('A', 'sv_65r', 'road'): 102, ('A', 'sv_uturn', 'deck'): 74,
         ('B', 'sv_65r', 'deck'): 70, ('B', 'sv_65r', 'pier'): 94, ('B', 'sv_uturn', 'deck'): 72}
REAL = {('A', 'sv_65r', 'deck'): 97, ('A', 'sv_65r', 'pier'): 108, ('A', 'sv_65r', 'road'): None, ('A', 'sv_uturn', 'deck'): 50,
        ('B', 'sv_65r', 'deck'): 90, ('B', 'sv_65r', 'pier'): 102, ('B', 'sv_uturn', 'deck'): 51}
def crop(path, b):
    im = np.array(Image.open(path).convert('L')).astype(float); H, W = im.shape
    return im[int(b[1] * H):int(b[3] * H), int(b[0] * W):int(b[2] * W)]
v7d, v8d = sys.argv[1], sys.argv[2]
print('| ชุด | มุม | จุด | จริง | เกม v7 (tester02) | อัตราส่วนแสง v8/v7 (linear) | ประมาณเกม v8 | ต่างจากจริง |')
print('|---|---|---|---|---|---|---|---|')
for set_, R in (('A', A), ('B', B)):
    for n, boxes in R.items():
        for k, b in boxes.items():
            l7 = tolin(crop(f'{v7d}/{n}.png', b)).mean(); l8 = tolin(crop(f'{v8d}/{n}.png', b)).mean()
            ratio = l8 / l7; g7 = GAME7.get((set_, n, k)); real = REAL.get((set_, n, k))
            if g7 is None: continue
            if real is None: real = crop(f'/home/claude/pim-3d/qa/ref/streetview_{n}.jpg', b).mean()
            g8 = todisp(tolin(g7) * ratio)
            print(f'| {set_} | {n} | {k} | {real:.0f} | {g7} | {ratio:.2f} | {g8:.0f} | {100 * (g8 / real - 1):+.0f}% |')
