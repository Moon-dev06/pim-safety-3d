# หัวไฟจราจรบนเกาะกลาง (sv_150: หัวไฟติดเสาโคมบนเกาะกลาง หันหาผู้ขับฝั่งเรา) + ปลอกขาวดำโคนเสา + หลักขาวดำเกาะพักคนข้าม (ประมาณจำนวน/ตำแหน่ง)
_sx = NAR_X + 0.7
for _k in range(2):                                         # 2 หัวซ้อน (ภาพจริงเห็นตู้เหลืองหลายตู้บนเกาะกลาง)
    _hz = 2.55 + _k * 1.15
    box('sig_med_head', _sx - 0.62, _sx - 0.18, SIG_END_Y - 0.30, SIG_END_Y - 0.02, _hz, _hz + 1.0, SIG_YEL_S, bevel=0.03)
    box('sig_med_brk', _sx - 0.18, _sx - 0.09, SIG_END_Y - 0.06, SIG_END_Y + 0.06, _hz + 0.4, _hz + 0.55, LAMP_POLE)
    for _j in range(3):
        bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.11, depth=0.04, location=(_sx - 0.40, SIG_END_Y - 0.33, _hz + 0.80 - _j * 0.32), rotation=(math.pi / 2, 0, 0))
        bpy.context.object.data.materials.append(SIG_LENS_S)
for _k in range(4):
    bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.135, depth=0.4, location=(_sx, SIG_END_Y, 0.23 + 0.2 + 0.4 * _k))
    bpy.context.object.data.materials.append(M['black'] if _k % 2 == 0 else M['white'])
for _py in (SIG_END_Y - 3.0, SIG_END_Y - 1.5, SIG_END_Y + 1.5, SIG_END_Y + 3.0):   # หลักขาวดำเตี้ยบนเกาะพักคนข้าม
    for _k in range(3):
        bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=0.075, depth=0.36, location=(NAR_X + 0.45, _py, 0.23 + 0.18 + 0.36 * _k))
        bpy.context.object.data.materials.append(M['black'] if _k % 2 == 0 else M['white'])
print('V11D median signal head + refuge bollards at Y', SIG_END_Y)
