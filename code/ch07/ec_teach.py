"""ec_teach.py — เลขคณิตบนเส้นโค้ง secp256k1 แบบสอน (TEACHING ONLY)

คำเตือน: โค้ดนี้เขียนเพื่อให้อ่านเข้าใจ ไม่ได้ป้องกันการโจมตีด้านเวลา (timing attack)
และไม่ได้ตรวจข้อผิดพลาดครบ ห้ามใช้สร้างกุญแจหรือลงลายมือชื่อสำหรับเหรียญจริงเด็ดขาด
"""
# พารามิเตอร์ของ secp256k1 ตามมาตรฐาน SEC 2
p = 2**256 - 2**32 - 977              # จำนวนเฉพาะของฟีลด์ (โมดูลัสของพิกัด)
n = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141  # อันดับของ G
G = (0x79BE667EF9DCBBAC55A06295CE870B07029BFCDB2DCE28D959F2815B16F81798,
     0x483ADA7726A3C4655DA4FBFC0E1108A8FD17B448A68554199C47D08FFB10D4B8)
INF = None                             # จุดที่อนันต์ ทำหน้าที่เหมือน "ศูนย์"


def on_curve(P):
    if P is INF:
        return True
    x, y = P
    return (y * y - (x * x * x + 7)) % p == 0


def point_add(P, Q):
    """บวกจุด P + Q บนเส้นโค้ง y^2 = x^3 + 7 (mod p)"""
    if P is INF:
        return Q
    if Q is INF:
        return P
    (x1, y1), (x2, y2) = P, Q
    if x1 == x2 and (y1 + y2) % p == 0:
        return INF                                  # P + (-P) = จุดที่อนันต์
    if P == Q:                                      # การทวีคูณจุด (point doubling)
        m = (3 * x1 * x1) * pow(2 * y1, -1, p) % p  # ความชันของเส้นสัมผัส
    else:
        m = (y2 - y1) * pow(x2 - x1, -1, p) % p     # ความชันของเส้นตรงผ่าน P, Q
    x3 = (m * m - x1 - x2) % p
    y3 = (m * (x1 - x3) - y1) % p                   # สะท้อนข้ามแกน x
    return (x3, y3)


def point_mul(k, P=G):
    """คูณสเกลาร์ k × P ด้วยวิธี double-and-add (อ่านบิตจากซ้ายไปขวา)"""
    R = INF
    for bit in bin(k)[2:]:
        R = point_add(R, R)          # เพิ่มเป็นสองเท่าทุกบิต
        if bit == "1":
            R = point_add(R, P)      # บวก P เมื่อบิตเป็น 1
    return R


def pubkey_bytes(K, compressed=True):
    """แปลงจุด K เป็นกุญแจสาธารณะ 33 ไบต์ (บีบอัด) หรือ 65 ไบต์ (ไม่บีบอัด)"""
    x, y = K
    if compressed:
        prefix = b"\x02" if y % 2 == 0 else b"\x03"
        return prefix + x.to_bytes(32, "big")
    return b"\x04" + x.to_bytes(32, "big") + y.to_bytes(32, "big")


def pubkey_from_bytes(b):
    """แปลงกลับจาก 33/65 ไบต์เป็นจุด (คำนวณ y จาก x เมื่อเป็นแบบบีบอัด)"""
    if b[0] == 4:
        return (int.from_bytes(b[1:33], "big"), int.from_bytes(b[33:65], "big"))
    x = int.from_bytes(b[1:33], "big")
    y = pow((x ** 3 + 7) % p, (p + 1) // 4, p)      # รากที่สอง เพราะ p mod 4 = 3
    if y % 2 != b[0] - 2:
        y = p - y
    return (x, y)


if __name__ == "__main__":
    k = 1                                  # กุญแจสาธิต ห้ามใช้กับเหรียญจริง
    K = point_mul(k)
    print("1*G == G       :", K == G)
    print("2*G บนเส้นโค้ง :", on_curve(point_mul(2)))
    print("n*G            :", point_mul(n))          # ต้องได้จุดที่อนันต์ (None)
    k = 0x1E99423A4ED27608A15A2616A2B0E9E52CED330AC530EDCC32C8FFC6A526AEDD
    K = point_mul(k)
    print("x =", format(K[0], "064x"))
    print("y =", format(K[1], "064x"))
    print("บีบอัด   :", pubkey_bytes(K).hex())
    print("ไม่บีบอัด:", pubkey_bytes(K, compressed=False).hex())
