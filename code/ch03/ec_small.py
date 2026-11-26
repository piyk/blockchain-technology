# จุดบนเส้นโค้ง y^2 = x^3 + 7 เมื่อคำนวณแบบมอดุโล p
def points(p: int):
    return [(x, y) for x in range(p) for y in range(p) if (y * y - x ** 3 - 7) % p == 0]

pts = points(17)
print("จำนวนจุดเมื่อ p = 17:", len(pts))
print(pts[:6], "...")

# ตรวจว่าจุดก่อกำเนิด G ของ secp256k1 อยู่บนเส้นโค้งจริง (ค่าจาก SEC 2)
p = 2**256 - 2**32 - 977
Gx = 0x79BE667EF9DCBBAC55A06295CE870B07029BFCDB2DCE28D959F2815B16F81798
Gy = 0x483ADA7726A3C4655DA4FBFC0E1108A8FD17B448A68554199C47D08FFB10D4B8
print("G อยู่บน secp256k1:", (Gy * Gy - Gx ** 3 - 7) % p == 0)
