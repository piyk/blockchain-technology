import hashlib
import sys

ALPHABET = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"

def sha256d(data: bytes) -> bytes:
    return hashlib.sha256(hashlib.sha256(data).digest()).digest()

def b58encode(data: bytes) -> str:
    n = int.from_bytes(data, "big")
    out = ""
    while n > 0:
        n, r = divmod(n, 58)          # หารด้วย 58 ซ้ำ ๆ เหมือนแปลงเลขฐาน
        out = ALPHABET[r] + out
    pad = len(data) - len(data.lstrip(b"\x00"))
    return "1" * pad + out            # ไบต์ 0x00 นำหน้าแต่ละตัวแทนด้วย "1"

def b58check_encode(version: bytes, payload: bytes) -> str:
    data = version + payload
    checksum = sha256d(data)[:4]      # 4 ไบต์แรกของ SHA256d
    return b58encode(data + checksum)

def b58check_decode(s: str) -> bytes:
    n = 0
    for ch in s:
        if ch not in ALPHABET:
            raise ValueError(f"อักขระ '{ch}' ไม่อยู่ในชุดอักขระ Base58")
        n = n * 58 + ALPHABET.index(ch)
    pad = len(s) - len(s.lstrip("1"))
    raw = b"\x00" * pad + n.to_bytes((n.bit_length() + 7) // 8, "big")
    data, checksum = raw[:-4], raw[-4:]
    if sha256d(data)[:4] != checksum:
        raise ValueError("checksum ไม่ถูกต้อง")
    return data

if __name__ == "__main__":
    h160 = bytes.fromhex("62e907b15cbf27d5425399ebf6f0fb50ebb88f18")
    addr = b58check_encode(b"\x00", h160)
    print("แอดเดรส  :", addr)
    print("ถอดกลับ  :", b58check_decode(addr).hex())
    typo = sys.argv[1] if len(sys.argv) > 1 else addr[:-1] + "b"
    try:
        b58check_decode(typo)
        print(typo, "→ ผ่าน")
    except ValueError as e:
        print(typo, "→", e)
