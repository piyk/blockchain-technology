"""sign_teach.py — ECDSA แบบสอน และผลของการใช้ค่า k ซ้ำ (TEACHING ONLY)

โปรแกรมนี้ลงลายมือชื่อ 2 ข้อความด้วยกุญแจส่วนตัวเดียวกันและค่า k เดียวกัน
แล้วแสดงว่าใครก็ตามที่เห็นลายมือชื่อทั้งสองคำนวณกุญแจส่วนตัวกลับได้
ห้ามใช้โค้ดนี้ลงลายมือชื่อจริง (ระบบจริงใช้ RFC 6979 หรือ BIP340 สร้าง k)
"""
import hashlib
from ec_teach import G, n, point_add, point_mul


def z_of(msg: bytes) -> int:
    return int.from_bytes(hashlib.sha256(msg).digest(), "big")


def ecdsa_sign(d, msg, k):
    r = point_mul(k)[0] % n
    s = pow(k, -1, n) * (z_of(msg) + r * d) % n
    return r, s


def ecdsa_verify(Q, msg, sig):
    r, s = sig
    w = pow(s, -1, n)
    X = point_add(point_mul(z_of(msg) * w % n), point_mul(r * w % n, Q))
    return X is not None and X[0] % n == r


d = 0xC0FFEE2025                     # กุญแจส่วนตัวสาธิต (เล็กเกินกว่าจะปลอดภัย)
Q = point_mul(d)                     # กุญแจสาธารณะ
k = 0x5EED1234                       # ค่า k ที่ถูกใช้ซ้ำ (ความผิดพลาด)
m1, m2 = b"pay Bob 1 BTC", b"pay Carol 2 BTC"
r1, s1 = ecdsa_sign(d, m1, k)
r2, s2 = ecdsa_sign(d, m2, k)
print("ลายมือชื่อ 1 ถูกต้อง:", ecdsa_verify(Q, m1, (r1, s1)))
print("ลายมือชื่อ 2 ถูกต้อง:", ecdsa_verify(Q, m2, (r2, s2)))
print("r ซ้ำกัน           :", r1 == r2)

# ผู้โจมตีรู้เพียง r, s1, s2 และข้อความทั้งสอง (ซึ่งเปิดเผยในบล็อกเชน)
z1, z2 = z_of(m1), z_of(m2)
k_found = (z1 - z2) * pow(s1 - s2, -1, n) % n
d_found = (s1 * k_found - z1) * pow(r1, -1, n) % n
print("k ที่คำนวณได้       :", hex(k_found))
print("กุญแจที่คำนวณได้    :", hex(d_found))
print("ตรงกับกุญแจจริง     :", d_found == d)
