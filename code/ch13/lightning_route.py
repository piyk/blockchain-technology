"""คำนวณยอด HTLC และเวลาหมดอายุของแต่ละช่วงในเส้นทาง Lightning
(code/ch13/lightning_route.py)

ค่าธรรมเนียมของโหนดกลาง = base_fee + amount × ppm / 1,000,000 (หน่วย msat ตาม BOLT 7)
คำนวณย้อนจากผู้รับไปหาผู้จ่าย เพราะโหนดกลางคิดค่าธรรมเนียมจากยอดที่ตนต้องส่งต่อ
"""
import hashlib, os

preimage = os.urandom(32)                       # R: ความลับที่เอริกสุ่มขึ้น
payment_hash = hashlib.sha256(preimage).hexdigest()

HEIGHT = 900_000                                # ความสูงบล็อกปัจจุบัน (สมมุติ)
amount = 100_000 * 1000                         # เอริกออกใบแจ้งหนี้ 100,000 sat (เป็น msat)
expiry = HEIGHT + 40                            # เวลาหมดอายุ HTLC ช่วงสุดท้าย
# (ชื่อโหนดกลาง, ค่าธรรมเนียมพื้นฐาน msat, ppm, cltv_expiry_delta) เรียงจากใกล้ผู้รับไปไกล
hops = [("ไดอานา", 1000, 100, 40), ("แคโรล", 0, 500, 40), ("บ็อบ", 1000, 1000, 40)]

route = [("ไดอานา", "เอริก", amount, expiry)]
for name, base, ppm, delta in hops:
    fee = base + amount * ppm // 1_000_000
    amount, expiry = amount + fee, expiry + delta
    sender = {"ไดอานา": "แคโรล", "แคโรล": "บ็อบ", "บ็อบ": "อลิซ"}[name]
    route.append((sender, name, amount, expiry))

print("payment hash H =", payment_hash[:16] + "…")
for frm, to, amt, exp in reversed(route):
    print(f"{frm:>6} → {to:<6} HTLC {amt / 1000:>10,.3f} sat  หมดอายุที่บล็อก {exp:,}")
print(f"อลิซจ่ายค่าธรรมเนียมรวม {(route[-1][2] - route[0][2]) / 1000:,.3f} sat")
assert hashlib.sha256(preimage).hexdigest() == payment_hash   # ใครถือ R ก็ปลด HTLC ได้
