"""คำนวณค่าธรรมเนียม ขนาดเสมือน อัตราค่าธรรมเนียม และจำนวนการยืนยันจากค่าที่อ่านได้บน block explorer

ค่าในโปรแกรมมาจากธุรกรรม 8dd32370…1769d9c บน signet (บล็อกความสูง 330000)
"""
import math
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

inputs = [100_111_161]                 # มูลค่าอินพุต (ซาโตชิ) ได้จากเอาต์พุตของธุรกรรมก่อนหน้า
outputs = [99_998_395, 110_925]        # มูลค่าเอาต์พุต (ซาโตชิ)
weight = 818                           # น้ำหนักธุรกรรม (WU)
block_height = 330_000                 # ความสูงของบล็อกที่บรรจุธุรกรรม
tip_height = int(sys.argv[1]) if len(sys.argv) > 1 else 332_224   # ความสูงล่าสุดของสายโซ่

fee = sum(inputs) - sum(outputs)
vsize = math.ceil(weight / 4)          # ขนาดเสมือน (vB) = น้ำหนัก ÷ 4 ปัดขึ้น
print("ค่าธรรมเนียม     :", fee, "sat")
print("ขนาดเสมือน       :", vsize, "vB")
print("อัตราค่าธรรมเนียม:", round(fee / vsize, 2), "sat/vB")
print("จำนวนการยืนยัน   :", tip_height - block_height + 1)
