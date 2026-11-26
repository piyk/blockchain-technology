"""attacker_success.py — ความน่าจะเป็นที่ผู้โจมตีจะตามทันสายโซ่สุจริต
ตามหัวข้อ 11 ของเอกสารไวต์เปเปอร์บิตคอยน์ (Nakamoto, 2008)

q = สัดส่วนแฮชเรตของผู้โจมตี, z = จำนวนบล็อกที่ผู้รับเงินรอ (จำนวนการยืนยัน)
"""
from math import exp


def attacker_success(q: float, z: int) -> float:
    p = 1.0 - q
    lam = z * (q / p)                 # จำนวนบล็อกที่ผู้โจมตีคาดว่าจะขุดได้ระหว่างรอ
    poisson = exp(-lam)               # P(ผู้โจมตีขุดได้ 0 บล็อก)
    total = 1.0
    for k in range(z + 1):
        if k > 0:
            poisson *= lam / k        # P(ผู้โจมตีขุดได้ k บล็อก) แบบปัวซง
        total -= poisson * (1 - (q / p) ** (z - k))
    return total


def min_confirmations(q: float, limit: float = 0.001) -> int:
    z = 0
    while attacker_success(q, z) >= limit:
        z += 1
    return z


if __name__ == "__main__":
    print("q = 0.10 และ q = 0.30")
    print(" z    P(q=0.10)    P(q=0.30)")
    for z in range(11):
        print(f"{z:2d}   {attacker_success(0.10, z):.7f}    {attacker_success(0.30, z):.7f}")
    print("\nจำนวนการยืนยันน้อยที่สุดที่ทำให้ P < 0.1%")
    for q in (0.10, 0.15, 0.20, 0.25, 0.30, 0.35, 0.40, 0.45):
        print(f"q = {q:.2f}  z = {min_confirmations(q)}")
