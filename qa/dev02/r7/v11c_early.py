
# ======== v11c (dev02 r7, 10 ธ.ค. 2026): จุดไฟ (light anchors) + วัสดุดวงไฟ + คราบผนัง v10 ========
# วัสดุดวงไฟเรืองแสงเฉพาะรังสีกล้อง (Light Path: Is Camera Ray): ตอนเรนเดอร์/อบ = ตัวหลอดสว่างเอง แต่ไม่ส่องแสงให้ผิวรอบข้าง
#   (ฉากเป็นแดดบ่าย แสงจากหลอดเล็กมาก และถ้าให้ส่องจริงจะเพิ่ม noise ในภาพอบ samples 128)
#   export_game_v11c.py อบ EMIT เพิ่มเฉพาะ chunk ที่มีหน้าใช้วัสดุ EMIT_ แล้วบวกเข้า lightmap
def emit_mat(name, col, strength, base=(0.85, 0.85, 0.83, 1)):
    m = bpy.data.materials.new('EMIT_' + name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = base; b.inputs['Roughness'].default_value = 0.3
    b.inputs['Emission Color'].default_value = col
    lp = nt.nodes.new('ShaderNodeLightPath'); mu = nt.nodes.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = strength
    nt.links.new(lp.outputs['Is Camera Ray'], mu.inputs[0]); nt.links.new(mu.outputs[0], b.inputs['Emission Strength'])
    return m
# ชนิดไฟ: (สีเรืองแสงในฉาก linear, ความแรง, สีสไปรต์ในเกม sRGB hex, ขนาดสไปรต์ ม.)
LIGHT_KINDS = {
    'shop_tube':   ((1.00, 0.88, 0.68, 1), 5.0, '#fff0d2', 1.6),    # หลอดฟลูออเรสเซนต์หน้าร้าน (ขาวอุ่น)
    'sign_light':  ((1.00, 0.78, 0.50, 1), 5.0, '#ffd9a0', 1.1),    # ไฟส่องป้ายร้าน
    'street_lamp': ((1.00, 0.72, 0.42, 1), 7.0, '#ffc878', 2.2),    # โคมไฟถนนบนเสาไฟฟ้า
    'booth':       ((1.00, 0.90, 0.74, 1), 5.0, '#fff2dc', 1.4),    # ไฟใต้ชายคาป้อมตำรวจ
    'station':     ((1.00, 0.86, 0.62, 1), 5.0, '#ffe4b0', 1.8),    # ไฟใต้หลังคา/ใต้ชั้นจำหน่ายตั๋ว สถานีสายสีชมพู
}
EMIT = {k: emit_mat(k, v[0], v[1]) for k, v in LIGHT_KINDS.items()}
LAMP_HOUSING = flat('lamp_housing_v11c', (0.33, 0.34, 0.35, 1), 0.5)    # ไม่ metallic (อบ DIFFUSE แล้วไม่ดำ)
LIGHTS = []          # [{type, x, y, z, color, size, n}] พิกัด Blender (X ขวา, Y ไปข้างหน้า, Z บน) เหมือน manifest.props.pos
V10_LIGHTS = OPT.get('v10lights', '1') == '1'   # v10lights=0: ไม่ใส่หลอดในตึก v10 (รัศมียูเทิร์น)
def add_light(kind, x, y, z, nrm):
    L = math.sqrt(sum(c * c for c in nrm)) or 1.0
    LIGHTS.append({'type': kind, 'x': round(x, 3), 'y': round(y, 3), 'z': round(z, 3), 'color': LIGHT_KINDS[kind][2],
                   'size': LIGHT_KINDS[kind][3], 'n': [round(c / L, 3) for c in nrm]})
def shop_tube(fx, face, d0, d1, y0, y1, z0, z1, src='v10'):
    """หลอดฟลูออเรสเซนต์แนวนอนติดหน้าตึกแนว X = fx (ตึก v10 หันหน้า ±X)"""
    bx('tube_v11c', fx, face, d0, d1, y0, y1, z0, z1, EMIT['shop_tube'])
    add_light('shop_tube', fx + face * (d0 + d1) / 2, (y0 + y1) / 2, (z0 + z1) / 2, (face, 0, 0))
POLES = []           # (x, y, h) เสาไฟฟ้าที่สร้างแล้ว -> ติดโคมไฟถนน (ไม่ใช้ random: ลำดับสุ่มของฉากเดิมไม่เปลี่ยน)

# v11c: คราบจางบนผนังตึก v10 (ตามพิกัดโลก — box() วางจุดยอดเป็นพิกัดโลก และ chunk ตอนอบก็อยู่ที่จุดกำเนิด) — ไม่เปลี่ยนสี/ผังตึก
def _grime_v10(n, l, src):
    gp = n.new('ShaderNodeNewGeometry'); sp = n.new('ShaderNodeSeparateXYZ'); l.new(gp.outputs['Position'], sp.inputs[0])
    def mth(op, a, c=None, d=None):
        t = n.new('ShaderNodeMath'); t.operation = op
        for i, v in enumerate((a, c, d)):
            if v is None: continue
            if isinstance(v, (int, float)): t.inputs[i].default_value = float(v)
            else: l.new(v, t.inputs[i])
        return t.outputs[0]
    def nz(a, b, scale, detail=3.0):
        cb = n.new('ShaderNodeCombineXYZ'); l.new(a, cb.inputs[0]); l.new(b, cb.inputs[1]) if not isinstance(b, float) else None
        if isinstance(b, float): cb.inputs[1].default_value = b
        t = n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = scale; t.inputs['Detail'].default_value = detail
        l.new(cb.outputs[0], t.inputs['Vector']); return t.outputs['Fac']
    def ss(v, a, b):
        t = n.new('ShaderNodeMapRange'); t.interpolation_type = 'SMOOTHSTEP'; t.clamp = True
        for k, x in (('Value', v), ('From Min', a), ('From Max', b)):
            if isinstance(x, (int, float)): t.inputs[k].default_value = float(x)
            else: l.new(x, t.inputs[k])
        return t.outputs['Result']
    along = mth('ADD', sp.outputs['X'], sp.outputs['Y']); Zs = sp.outputs['Z']
    base = mth('SUBTRACT', 1.0, ss(Zs, 0.05, mth('MULTIPLY_ADD', nz(mth('MULTIPLY', along, 1.3), 0.0, 1.0, 2.0), 0.5, 0.3)))
    st = ss(nz(mth('MULTIPLY', along, 2.6), mth('MULTIPLY', Zs, 0.09), 1.0), 0.55, 0.68)
    bl_ = ss(nz(mth('MULTIPLY', along, 0.35), mth('MULTIPLY', Zs, 0.45), 1.0, 4.0), 0.5, 0.75)
    g = mth('ADD', mth('ADD', mth('MULTIPLY', base, 0.42), mth('MULTIPLY', st, 0.16)), mth('MULTIPLY', bl_, 0.14))
    g = mth('MINIMUM', g, 1.0)
    mx = n.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; l.new(g, mx.inputs[0])
    l.new(src, mx.inputs[6]); mx.inputs[7].default_value = (0.55, 0.52, 0.47, 1)
    return mx.outputs[2]
