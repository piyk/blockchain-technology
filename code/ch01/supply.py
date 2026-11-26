"""คำนวณจำนวนบิตคอยน์สูงสุดที่จะถูกสร้างขึ้นจากตารางการลดรางวัลกึ่งหนึ่ง"""
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

COIN = 100_000_000            # 1 BTC = 100,000,000 ซาโตชิ
HALVING_INTERVAL = 210_000    # ลดรางวัลกึ่งหนึ่งทุก 210,000 บล็อก

subsidy = 50 * COIN           # เงินอุดหนุนบล็อกช่วงแรก 50 BTC (เก็บเป็นซาโตชิ)
total = 0
era = 0
while subsidy > 0:
    if era < 6:
        print(f"ช่วงที่ {era + 1}: บล็อก {era * HALVING_INTERVAL:>9,} ขึ้นไป "
              f"ได้บล็อกละ {subsidy / COIN:>10.8f} BTC")
    total += subsidy * HALVING_INTERVAL
    subsidy //= 2             # หารแล้วปัดเศษทิ้ง เหมือนการเลื่อนบิตในโค้ดของ Bitcoin Core
    era += 1

print("จำนวนช่วงที่มีเงินอุดหนุน:", era)
print(f"อุปทานสูงสุด: {total:,} ซาโตชิ = {total / COIN:,.8f} BTC")
