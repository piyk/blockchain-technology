"""schnorr_teach.py — ลายมือชื่อ Schnorr ตาม BIP340 และการปรับกุญแจของ Taproot (TEACHING ONLY)

เขียนตามรหัสเทียมใน BIP340 และ BIP341 เพื่อการเรียนเท่านั้น
ห้ามใช้ลงลายมือชื่อหรือสร้างแอดเดรสสำหรับเหรียญจริง
"""
import hashlib
from ec_teach import G, n, p, point_add, point_mul


def tagged_hash(tag: str, msg: bytes) -> bytes:
    t = hashlib.sha256(tag.encode()).digest()
    return hashlib.sha256(t + t + msg).digest()


def xbytes(P):
    return P[0].to_bytes(32, "big")


def lift_x(x: int):
    """คืนจุดที่มีพิกัด x นี้และ y เป็นเลขคู่ (กุญแจแบบ x-only ของ BIP340)"""
    y = pow((x ** 3 + 7) % p, (p + 1) // 4, p)
    if (y * y - x ** 3 - 7) % p:
        raise ValueError("x ไม่อยู่บนเส้นโค้ง")
    return (x, y if y % 2 == 0 else p - y)


def schnorr_sign(seckey: int, msg: bytes, aux: bytes = bytes(32)) -> bytes:
    P = point_mul(seckey)
    d = seckey if P[1] % 2 == 0 else n - seckey
    t = (d ^ int.from_bytes(tagged_hash("BIP0340/aux", aux), "big")).to_bytes(32, "big")
    k0 = int.from_bytes(tagged_hash("BIP0340/nonce", t + xbytes(P) + msg), "big") % n
    R = point_mul(k0)
    k = k0 if R[1] % 2 == 0 else n - k0
    e = int.from_bytes(tagged_hash("BIP0340/challenge", xbytes(R) + xbytes(P) + msg), "big") % n
    return xbytes(R) + ((k + e * d) % n).to_bytes(32, "big")


def schnorr_verify(pubx: bytes, msg: bytes, sig: bytes) -> bool:
    P = lift_x(int.from_bytes(pubx, "big"))
    r, s = int.from_bytes(sig[:32], "big"), int.from_bytes(sig[32:], "big")
    if r >= p or s >= n:
        return False
    e = int.from_bytes(tagged_hash("BIP0340/challenge", sig[:32] + pubx + msg), "big") % n
    R = point_add(point_mul(s), point_mul(n - e, P))      # R = sG - eP
    return R is not None and R[1] % 2 == 0 and R[0] == r


def taproot_output_key(internal_x: bytes) -> bytes:
    """กุญแจผลลัพธ์ Q = P + t×G เมื่อไม่มี script tree (BIP86 / BIP341)"""
    P = lift_x(int.from_bytes(internal_x, "big"))
    t = int.from_bytes(tagged_hash("TapTweak", internal_x), "big")
    return xbytes(point_add(P, point_mul(t)))


if __name__ == "__main__":
    sig = schnorr_sign(3, bytes(32))
    pub = xbytes(point_mul(3))
    print("กุญแจสาธารณะ x-only:", pub.hex())
    print("ลายมือชื่อ 64 ไบต์ :", sig.hex())
    print("ตรวจผ่าน           :", schnorr_verify(pub, bytes(32), sig))
