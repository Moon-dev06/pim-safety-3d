# tester03 r4 — R-79: ต้นไม้ env_tree44 ซ่อนทีละวัสดุ หาว่าเส้นขาวห้อยมาจากวัสดุไหน (ทดสอบในหน้าเท่านั้น)
from t03lib import *
D = f"{IMG}/tree_probe"
async def go(p):
    t = T(p, query='startY=-150', vw=1280, vh=720)
    await t.open(); await t.ev(NOLOOP); await t.ev("(()=>{__game.setRiderVisible(false);return 1})()")
    print(await t.ev("(()=>{const s={}; __game.scene.traverse(o=>{if(o.isMesh&&o.material&&/cypres|Vine|bald/i.test(o.material.name)){const k=o.material.name.slice(0,30)+(o.visible?'':'(hidden)'); s[k]=(s[k]||0)+1;}}); return s})()"))
    pos, look = (-3.0, 2.2, 152.0), (-9.0, 5.5, 162.0)
    for tag, rx in [('0_now', None), ('1_hide_needles', 'needles'), ('2_hide_leaves4', 'Leaves_4'), ('3_hide_branches', 'Branches')]:
        if rx: await t.ev(f"(()=>{{__game.scene.traverse(o=>{{if(o.isMesh&&o.material&&/{rx}/.test(o.material.name)) o.visible=false;}}); return 1}})()")
        await grab(t, f'{D}/{tag}.jpg', pos, look, 60, False)
    await t.close()
run(go)
