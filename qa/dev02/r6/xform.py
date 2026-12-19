# ค่าแปลงพิกัด โลก (WGS84) -> เกม (เมตร, Blender X ขวา / Y ไปข้างหน้า) — dev02 r6
import math
LAT0, LON0 = 13.9009, 100.5380      # จุดอ้างอิง (บนเส้นกลางถนนขาออก/ขาเข้าเมือง ฝั่ง westbound ใกล้ยูเทิร์น)
HEAD = 290.0                        # ทิศขี่ในเกม (+Y) = azimuth 290° จากทิศเหนือ (ไปทาง WNW, เข้าหาปากเกร็ด)
R = 6378137.0
C_Y = 7.0                           # เลื่อนตามแนวถนน: Y_game = Y' + C_Y
X_WB, X_EB = 1.3, 27.0              # เส้นกลางถนนฝั่งเรา/ฝั่งตรงข้ามใน OSM (X')
G_WB, G_EB = -1.5, 20.0             # ค่าเดียวกันในเกม ( (ROAD_L+MED_L)/2 , (MED_R+ROAD_R)/2 )
_t = math.radians(HEAD)
U = (math.sin(_t), math.cos(_t)); RV = (math.cos(_t), -math.sin(_t))
KX = math.cos(math.radians(LAT0))
def en(lat, lon):
    return ((lon - LON0) * math.pi / 180 * R * KX, (lat - LAT0) * math.pi / 180 * R)
def raw(lat, lon):
    e, n = en(lat, lon)
    return (e * RV[0] + n * RV[1], e * U[0] + n * U[1])
def xmap(xp):
    """X' (OSM ตั้งฉากถนน) -> X เกม: ฝั่งซ้าย (ใต้) เลื่อนคงที่, ช่วงระหว่างเส้นกลางสองฝั่งบีบเชิงเส้น, ฝั่งขวา (เหนือ) เลื่อนคงที่"""
    if xp <= X_WB: return xp - X_WB + G_WB
    if xp >= X_EB: return xp - X_EB + G_EB
    return G_WB + (xp - X_WB) * (G_EB - G_WB) / (X_EB - X_WB)
def game(lat, lon):
    xp, yp = raw(lat, lon)
    return (xmap(xp), yp + C_Y)
def inv(X, Y):
    """เกม -> (lat, lon)"""
    if X <= G_WB: xp = X - G_WB + X_WB
    elif X >= G_EB: xp = X - G_EB + X_EB
    else: xp = X_WB + (X - G_WB) * (X_EB - X_WB) / (G_EB - G_WB)
    yp = Y - C_Y
    e = xp * RV[0] + yp * U[0]; n = xp * RV[1] + yp * U[1]
    return (LAT0 + n / R * 180 / math.pi, LON0 + e / (R * KX) * 180 / math.pi)
