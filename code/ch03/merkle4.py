import hashlib
import sys

def sha256d(data: bytes) -> bytes:
    return hashlib.sha256(hashlib.sha256(data).digest()).digest()

# ข้อมูล 4 รายการ (แทนธุรกรรม 4 รายการ) แก้เป็นข้อความของตนเองได้จากบรรทัดคำสั่ง
items = sys.argv[1:5] if len(sys.argv) >= 5 else ["A", "B", "C", "D"]

hA, hB, hC, hD = (sha256d(s.encode()) for s in items)   # ชั้นใบ
hAB = sha256d(hA + hB)                                    # ชั้นกลาง: ต่อไบต์แล้วแฮช
hCD = sha256d(hC + hD)
root = sha256d(hAB + hCD)                                 # ราก

for name, h in [("HA", hA), ("HB", hB), ("HC", hC), ("HD", hD),
                ("HAB", hAB), ("HCD", hCD), ("Merkle root", root)]:
    print(f"{name:12} {h.hex()}")
