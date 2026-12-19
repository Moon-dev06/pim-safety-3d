# tester01 รอบ 7 (ฉาก v11c + Vespa/Remy + ทรงตัวง่ายขึ้น): ใช้ t6lib/t5lib เดิม แต่พอร์ต 8790 (dist-real ที่ทีมเปิดไว้) ภาพไป img/tester01_r7
import os
import t6lib, t01lib
from t6lib import *
t01lib.BASE = os.environ.get('T7_BASE', 'http://localhost:8790/index.html')
t01lib.IMG = '/home/claude/pim-3d/qa/reports/img/tester01_r7'
os.makedirs(t01lib.IMG, exist_ok=True)
ERRF = lambda t: [e for e in t.errs if 'fonts.g' not in e]
CONF = lambda t: [c for c in t.cons if 'GPU stall' not in c and 'ERR_FAILED' not in c][:30]
# เครื่องทดสอบใช้ร่วมกับ agent อื่น: ถ้า chrome ล่ม (OOM) หรือเกม reload เอง (webglcontextrestored -> location.reload) ให้จบ process ทันที (สคริปต์ runner จะรันใหม่)
import sys as _sys
_open0 = T.open
async def _open7(self):
    r = await _open0(self)
    def _bye(why):
        print('ABORT', why, flush=True); _sys.stdout.flush(); os._exit(3)
    self.pg.on('crash', lambda *_: _bye('page crashed (OOM?)'))
    self.pg.on('framenavigated', lambda f: _bye('page navigated/reloaded (webgl context lost?)') if f == self.pg.main_frame else None)
    return r
T.open = _open7
