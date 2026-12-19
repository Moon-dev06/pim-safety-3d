# สร้าง build_junction_v11d.py จาก build_junction_v11c.py (ไม่แก้ v10/v11/v11c) — แทนข้อความ ทุกจุดต้องเจอตามจำนวนพอดี ไม่งั้นหยุด
#   v11d = แก้ tester02 r7: (1) เอาโคมออกจากเสาไฟฟ้า + เสาโคมเหล็กเกาะกลาง/ราวสะพาน (2) พื้นรอบนอก procedural + ตึกแถวประมาณเติมช่องว่าง + รั้ว
#          (3) FAC_PAL โทนตึกแถวไทย (ขาวหม่น/เทา/ครีม/เบจ ≥85%) + ตึกขาวรอบ TYREPLUS (4) ไฟจราจรท้ายฉาก Y −196 -> −170 + หัวไฟเกาะกลาง
#          (5) พื้นเกาะกลางใต้สะพานเป็นลานคอนกรีตเทา + ย้ายต้นไม้ที่ชนตอม่อสายสีชมพู Y 128 -> 140
import sys
D = '/home/claude/pim-3d/qa/dev02/r8/'
SRC = '/mnt/user-data/outputs/pim3d_render/build_junction_v11c.py'
DST = '/mnt/user-data/outputs/pim3d_render/build_junction_v11d.py'
s = open(SRC, encoding='utf-8').read()
def rep(old, new, count=1):
    global s
    n = s.count(old)
    if n != count:
        sys.exit(f'pattern count {n} != {count}: {old[:90]!r}')
    s = s.replace(old, new)
R = lambda f: open(D + f, encoding='utf-8').read()

s = """# v11d (dev02 r8, 12 ธ.ค. 2026): = v11c + แก้ tester02 r7 (โคมไฟถนน/พื้นรอบนอก/สีตึก/ไฟจราจรท้ายฉาก/เกาะกลาง) — สร้างจาก v11c ด้วย qa/dev02/r8/make_v11d.py
#     ผังถนน เลน ช่องกลับรถ เส้นหยุด ไฟจราจรด่าน 1 สายสีชมพู เท่า v11c ทุกค่า ; เปลี่ยน manifest.signals[2].py −196 -> −170 (sig150=v10 = เดิม)
#     ไม่มีภาพถ่าย/ตัวหนังสือ/โลโก้ใหม่ ; ภาพพื้นรอบนอกสร้างด้วย numpy ในสคริปต์นี้ (real/ground_far_v11d.png)
""" + s

# ---- early: EST + WHITE + landuse ----
rep("print('MOUTHS v11', MOUTHS)\n", "print('MOUTHS v11', MOUTHS)\n" + R('v11d_early.py') + "GROUND_LANDUSE = " + R('landuse_lit.txt') + "   # OSM landuse/amenity (qa/dev02/r8/landuse.py)\n")

# ---- (5) พื้นเกาะกลาง: bconc (Poly Haven brushed_concrete ออกน้ำตาล) -> ลานคอนกรีตเทาแผ่น 2 ม. + คราบน้ำมันจาง ----
rep("# ถนนหลัก + ปากซอย\n", """# v11d: พื้นเกาะกลาง/หัวเกาะ/ฐานป้อม (เดิม M['bconc'] = texture brushed_concrete ออกสีน้ำตาลดินในเกม t02r7 #7) -> คอนกรีตเทาแผ่น 2 ม. (procedural ไม่พึ่ง texture)
M['bconc'] = clean_concrete_mat('median_plaza_v11d', base=0.30, slab=2.0, tint=(1.0, 1.0, 0.98))
# ถนนหลัก + ปากซอย
""")

# ---- (1) โคม: แทนลูปโคมบนเสาไฟฟ้าของ v11c ----
a = s.index("\n# v11c: โคมไฟถนนบนเสาไฟฟ้าที่มีอยู่"); b = s.index("print('V11C street lamps', len(POLES))\n") + len("print('V11C street lamps', len(POLES))\n")
assert s.count("# v11c: โคมไฟถนนบนเสาไฟฟ้าที่มีอยู่") == 1 and a < b
s = s[:a] + "\n" + R('v11d_lamps.py') + s[b:]

# ---- (4) ไฟจราจรท้ายฉาก ----
rep("signal(ROAD_L - 0.8, -196.0, NAR_X - 1.0, +1, head=flat('sig_yellow', (0.85, 0.62, 0.05, 1), 0.5))   # v7: ตู้ไฟเหลือง (sv_150)\n",
    "signal(ROAD_L - 0.8, SIG_END_Y, NAR_X - 1.0, +1, head=flat('sig_yellow', (0.85, 0.62, 0.05, 1), 0.5))   # v7: ตู้ไฟเหลือง (sv_150) ; v11d: Y −196 -> −170 (dev02_r8 §4)\n"
    + R('v11d_medsig.py'))

# ---- (3) สีหน้าตึก ----
a = s.index("FAC_PAL = [(0.60, 0.50, 0.33, 1)"); b = s.index("TILE_PAL = ")
s = s[:a] + """# v11d (t02r7 #4 "เมืองของเล่น"): โทนตึกแถวไทยจริง — ขาวหม่น 5 / เทาหม่น 4 / ครีม 4 / เบจซีด 4 = 17 จาก 20 (85%) ; สีพาสเทลเหลือ 3 (15%) และอ่อนลง
FAC_PAL = [(0.64, 0.63, 0.59, 1), (0.46, 0.46, 0.44, 1), (0.62, 0.57, 0.45, 1), (0.55, 0.48, 0.37, 1), (0.60, 0.60, 0.57, 1),
           (0.42, 0.50, 0.42, 1), (0.40, 0.40, 0.39, 1), (0.60, 0.54, 0.42, 1), (0.52, 0.46, 0.37, 1), (0.62, 0.60, 0.55, 1),
           (0.50, 0.49, 0.46, 1), (0.64, 0.59, 0.48, 1), (0.42, 0.48, 0.55, 1), (0.50, 0.45, 0.38, 1), (0.58, 0.58, 0.56, 1),
           (0.32, 0.32, 0.31, 1), (0.58, 0.53, 0.43, 1), (0.56, 0.50, 0.40, 1), (0.60, 0.45, 0.38, 1), (0.66, 0.64, 0.58, 1)]
WHITE_PAL = [(0.66, 0.65, 0.61, 1), (0.62, 0.62, 0.59, 1), (0.64, 0.63, 0.58, 1)]   # v11d: ตึกที่ Street View เป็นสีขาว (WHITE_IDS)
""" + s[b:]
rep("TILE_PAL = [(0.52, 0.44, 0.33, 1), (0.30, 0.45, 0.43, 1), (0.34, 0.21, 0.13, 1), (0.58, 0.58, 0.55, 1), (0.20, 0.30, 0.44, 1)]",
    "TILE_PAL = [(0.52, 0.48, 0.40, 1), (0.45, 0.45, 0.43, 1), (0.38, 0.30, 0.24, 1), (0.58, 0.58, 0.55, 1), (0.40, 0.44, 0.44, 1)]   # v11d: กระเบื้องโทนกลาง")
rep("def facade_v11(style):\n", "def facade_v11(style, pal=None):\n")
rep("    m = bpy.data.materials.new('fac_v11_' + style); m.use_nodes = True\n", "    m = bpy.data.materials.new('fac_v11_' + style + ('_w' if pal else '')); m.use_nodes = True\n    PAL_ = pal or FAC_PAL   # v11d\n")
rep("FAC_PAL)                # สีต่อคูหา", "PAL_)                # สีต่อคูหา")
rep("        wall = PAL(WN(S, 1.0), FAC_PAL)", "        wall = PAL(WN(S, 1.0), PAL_)")
rep("M_('ADD', S, 11.0)), 0.18 if style != 'house' else 0.06)", "M_('ADD', S, 11.0)), (0.10 if not pal else 0.0) if style != 'house' else 0.04)")
rep("FAC11 = {k: facade_v11(k) for k in ('shop', 'row', 'house', 'big', 'tower', 'flat')}\n",
    "FAC11 = {k: facade_v11(k) for k in ('shop', 'row', 'house', 'big', 'tower', 'flat')}\nFAC11.update({k + '_w': facade_v11(k, WHITE_PAL) for k in ('shop', 'row', 'house')})   # v11d\n")
rep("    style = 'flat' if B['far'] else B['cls']\n", "    style = 'flat' if B['far'] else B['cls']\n    if B.get('white') and style in ('shop', 'row', 'house'): style += '_w'   # v11d\n")
rep("    N_BLD[style] += 1\n    return h\n", "    N_BLD[style] = N_BLD.get(style, 0) + 1\n    return h\n")
rep("        N_BLD['gable'] += 1\n", "        N_BLD['gable'] += 1\n")
rep("    gable = (B['cls'] == 'house' and len(P) == 4 and not B['far'])\n", "    gable = (B['cls'] == 'house' and len(P) == 4 and not B['far'])\n")

# ---- (5) ต้นไม้ชนตอม่อสายสีชมพู (ตอม่อ Y 125.2 ที่ X ~27.7 ; ต้นไม้ X 28.2 Y 128) -> Y 140 (กลางระหว่างตอม่อ 125.2/155.2) ----
rep("for ty in (-140, -96, -60, 52, 90, 128):\n", "for ty in (-140, -96, -60, 52, 90, 140):   # v11d: 128 -> 140 (t02r7 #6 กิ่งทะลุตอม่อสายสีชมพู)\n")

# ---- (2) พื้นรอบนอก ----
a = s.index("if OPT.get('far_ground', '1') == '1':\n"); b = s.index("        SIGN_OBJS.append(obj_from_bm('SIGN_ground_far', bm, _gm))\n") + len("        SIGN_OBJS.append(obj_from_bm('SIGN_ground_far', bm, _gm))\n")
old = s[a:b]
new = R('v11d_ground.py') + """
if OPT.get('far_ground', '1') == '1' and OPT.get('ground', 'v11d') == 'v11d':
    import numpy as _np
    _t = time.time(); _GW = int(OPT.get('ground_res', 2048))
    _FL_E, _FR_E, _YA, _YB, _XM, _KN, _KU = FRONT_L - 0.5, FRONT_R + 0.5, Y0 - 40.0, Y1 + 20.0, 600.0, 150.0, 0.72
    _arr = _ground_tex(_GW, _FL_E, _FR_E, _YA, _YB, _XM, _KN, _KU)
    _gp = os.path.join(REAL, 'ground_far_v11d.png')
    _gi = bpy.data.images.new('ground_far_v11d', _GW, _GW, alpha=False)
    _px = _np.ones((_GW, _GW, 4), _np.float32); _px[..., :3] = _arr.astype(_np.float32) / 255.0
    _gi.pixels.foreach_set(_px.ravel()); _gi.filepath_raw = _gp; _gi.file_format = 'PNG'; _gi.save()
    print('V11D ground texture', _GW, '%.1fs' % (time.time() - _t))
    _gm = bpy.data.materials.new('SIGN_ground_far_v11d'); _gm.use_nodes = True
    _gn = _gm.node_tree.nodes; _gb = _gn['Principled BSDF']; _gb.inputs['Roughness'].default_value = 0.95
    _gt = _gn.new('ShaderNodeTexImage'); _gt.image = _gi
    _gx = _gn.new('ShaderNodeMix'); _gx.data_type = 'RGBA'; _gx.blend_type = 'MULTIPLY'; _gx.inputs[0].default_value = 1.0
    _gx.inputs[7].default_value = (0.344, 0.344, 0.344, 1)
    _gm.node_tree.links.new(_gt.outputs[0], _gx.inputs[6]); _gm.node_tree.links.new(_gx.outputs[2], _gb.inputs['Base Color'])
    _V = lambda y: (y - _YA) / (_YB - _YA)
    for _side in (-1, 1):
        _md = (_FL_E + _XM) if _side < 0 else (_XM - _FR_E)
        _cols = [(0.0, 0.0), (_KN, _KU), (_md, 1.0)]          # (ระยะจากแนวหน้าตึก, u ในครึ่งภาพ)
        bm = bmesh.new(); uvl = bm.loops.layers.uv.new()
        for (d0, u0), (d1, u1) in zip(_cols, _cols[1:]):
            x0, x1 = (_FL_E - d0, _FL_E - d1) if _side < 0 else (_FR_E + d0, _FR_E + d1)
            U0, U1 = (0.5 - 0.5 * u0, 0.5 - 0.5 * u1) if _side < 0 else (0.5 + 0.5 * u0, 0.5 + 0.5 * u1)
            q = [(x0, _YA), (x1, _YA), (x1, _YB), (x0, _YB)]; uq = [(U0, 0.0), (U1, 0.0), (U1, 1.0), (U0, 1.0)]
            if _side < 0: q, uq = q[::-1], uq[::-1]             # หน้าหันขึ้น (+Z)
            f = bm.faces.new([bm.verts.new((x, y, -0.12)) for x, y in q])
            for lp, uvv in zip(f.loops, uq): lp[uvl].uv = uvv
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
        SIGN_OBJS.append(obj_from_bm('SIGN_ground_far', bm, _gm))
elif """ + old[3:]   # 'if OPT...' -> 'elif OPT...' (ground=v10 = ภาพสีเดียวเดิม)
s = s[:a] + new + s[a + len(old):]
rep("EXPORT_FAR_X = 60.0     # v11:", R('v11d_walls.py') + "EXPORT_FAR_X = 60.0     # v11:")

open(DST, 'w', encoding='utf-8').write(s)
print('wrote', DST, len(s))
