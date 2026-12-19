from ztie import *
O = '/home/claude/pim-3d/qa/reports/img/tester03_zfight_r1/test'
async def go(p):
    t = await opengame(p)
    for i, v in enumerate([{'mode': 'pov', 'X': 2.6, 'Y': -150}, {'mode': 'pov', 'X': 2.6, 'Y': -150}, {'mode': 'pov', 'X': 2.6, 'Y': -60}]):
        r = await t.ev("([v,w])=>window.__tieView(v,w)", [v, True])
        print(i, r['cnt'], r['ms'], r['cam'], flush=True)
        save_url(r['img'], f'{O}/t{i}.jpg')
        if r['mask']: save_url(r['mask'], f'{O}/t{i}_mask.png')
    # control: LEQUAL twice deterministic?
    a = await t.ev("(v)=>window.__plain(v)", {'mode': 'pov', 'X': 2.6, 'Y': -60}); b = await t.ev("(v)=>window.__plain(v)", {'mode': 'pov', 'X': 2.6, 'Y': -60})
    print('control same', a == b)
    await t.close()
run(go)
