
# v11c: โคมไฟถนนบนเสาไฟฟ้าที่มีอยู่ (ฉาก v10/v11 มีแต่เสาไฟฟ้า ไม่มีโคม) — แขนยื่นเข้าหาถนน 1.9 ม. ที่ z 7.0 (ต่ำกว่าคอนสายไฟ 7.6)
#   ทุกต้นทั้งสองฝั่ง ; ไม่ใช้ random
for (_px, _py, _ph) in POLES:
    _s = 1.0 if _px < 0 else -1.0                      # ฝั่งซ้ายยื่นไป +X / ฝั่งขวายื่นไป -X
    _x = lambda d: _px + _s * d
    box('lamp_arm', min(_x(0.15), _x(1.55)), max(_x(0.15), _x(1.55)), _py - 0.035, _py + 0.035, 7.0, 7.07, LAMP_HOUSING)
    box('lamp_head', min(_x(1.45), _x(2.05)), max(_x(1.45), _x(2.05)), _py - 0.13, _py + 0.13, 6.96, 7.12, LAMP_HOUSING)
    box('lamp_lens', min(_x(1.52), _x(1.98)), max(_x(1.52), _x(1.98)), _py - 0.10, _py + 0.10, 6.935, 6.955, EMIT['street_lamp'])
    add_light('street_lamp', _x(1.75), _py, 6.93, (0, 0, -1))
print('V11C street lamps', len(POLES))
