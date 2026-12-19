# v11d: รั้ว/กำแพงแนวที่ดินตรงช่องว่างแนวหน้าตึกที่ไม่เติมตึก (ประมาณ — ไม่มีภาพยืนยัน)
WALL_V11D = flat('plot_wall_v11d', (0.52, 0.52, 0.49, 1), 0.85)
box('plot_wall_v11d', FRONT_L - 0.45, FRONT_L - 0.30, -234.0, -210.6, -0.2, 1.8, WALL_V11D)      # หน้า The Key (ต่อจากรั้วที่ดิน sv_150)
for _py in [-398.0 + 3.0 * k for k in range(int((398.0 - 268.0) / 3.0) + 1)]:                       # ขวา Y −398..−268 (ไม่เข้า chunk_R-11 Y<−400: ขนาด lightmap คงเดิม): เสาปูน + ลวด (แบบรั้ว sv_150)
    box('plot_post_v11d', FRONT_R + 0.30, FRONT_R + 0.42, _py - 0.06, _py + 0.06, -0.2, 1.5, M['conc'])
for _zz in (0.4, 0.9, 1.4):
    box('plot_wire_v11d', FRONT_R + 0.35, FRONT_R + 0.37, -398.0, -268.0, _zz, _zz + 0.02, M['steel'])
print('V11D plot walls/fences done')
