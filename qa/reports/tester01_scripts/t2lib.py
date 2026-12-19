# tester01 รอบ 2: ใช้ตัวช่วยรอบ 1 แต่เปลี่ยนพอร์ต 8766 และโฟลเดอร์ภาพ tester01_r2
import t01lib
t01lib.BASE = 'http://localhost:8766/index.html'
t01lib.IMG = '/home/claude/pim-3d/qa/reports/img/tester01_r2'
import os; os.makedirs(t01lib.IMG, exist_ok=True)
from t1lib2 import *
