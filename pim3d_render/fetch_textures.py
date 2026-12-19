# ดาวน์โหลด texture 2K จาก Poly Haven (CC0) ลงโฟลเดอร์ Downloads (ใช้กับ build_junction.py)
import json, os, urllib.request, threading
DST = os.path.join(os.path.expanduser('~'), 'Downloads')
IDS = ['asphalt_02', 'concrete_wall_004', 'patterned_paving', 'plastered_wall_02', 'white_plaster_02',
       'brushed_concrete', 'concrete_floor_02', 'corrugated_iron_02', 'rusty_metal_02']
LOG = os.path.join(DST, 'pim3d_render', 'log_fetch.txt')
def get(u):
    return urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'PIM-Safety-Challenge/1.0'}), timeout=60).read()
def run():
    lines = []
    for i in IDS:
        try:
            f = json.loads(get('https://api.polyhaven.com/files/' + i))
            for mp, key in (('Diffuse', 'diff'), ('nor_gl', 'nor'), ('Rough', 'rough')):
                p = os.path.join(DST, f'ph_{i}_{key}_2k.jpg')
                if os.path.exists(p) and os.path.getsize(p) > 10000:
                    lines.append('skip ' + p); continue
                u = f[mp]['2k']['jpg']['url']
                open(p, 'wb').write(get(u)); lines.append(f'ok {p} {os.path.getsize(p)}')
        except Exception as e:
            lines.append(f'ERR {i} {e}')
        open(LOG, 'w').write('\n'.join(lines))
    lines.append('ALLDONE'); open(LOG, 'w').write('\n'.join(lines))
threading.Thread(target=run, daemon=True).start()
print('fetch started')
