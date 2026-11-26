"""ลายมือชื่อแบบ Schnorr ขนาดของเล่น — ใช้ตัวเลขเล็กเพื่อให้เห็นขั้นตอน ห้ามใช้จริง"""
import hashlib

p, q, g = 2039, 1019, 4          # p = 2q + 1 และ g มีอันดับ q (ระบบจริงใช้ secp256k1 ดูบทที่ 7)

def H(*parts) -> int:
    data = "|".join(str(x) for x in parts).encode()
    return int.from_bytes(hashlib.sha256(data).digest(), "big") % q

def keygen(x: int):
    return x, pow(g, x, p)       # กุญแจส่วนตัว x และกุญแจสาธารณะ y = g^x mod p

def sign(x: int, msg: str):
    k = H("nonce", x, msg) or 1  # ค่าสุ่มต่อข้อความ (ในที่นี้กำหนดจากกุญแจและข้อความ)
    R = pow(g, k, p)
    e = H(R, msg)
    s = (k + e * x) % q
    return R, s

def verify(y: int, msg: str, sig) -> bool:
    R, s = sig
    e = H(R, msg)
    return pow(g, s, p) == (R * pow(y, e, p)) % p

x, y = keygen(777)                                   # อลิซเก็บ x เป็นความลับ เปิดเผย y
msg = "Alice pays Bob 1 BTC"
sig = sign(x, msg)
print("กุญแจสาธารณะ y          :", y)
print("ลายมือชื่อ (R, s)        :", sig)
print("ตรวจข้อความเดิม         :", verify(y, msg, sig))
print("ตรวจข้อความที่ถูกแก้     :", verify(y, "Alice pays Bob 9 BTC", sig))
_, y_other = keygen(778)
print("ตรวจด้วยกุญแจของคนอื่น  :", verify(y_other, msg, sig))
print("ลายมือชื่อของข้อความอื่น:", sign(x, "Alice pays Carol 1 BTC"))
