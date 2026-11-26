"""address_teach.py — จากกุญแจสาธารณะสู่แอดเดรส P2PKH และ P2WPKH (TEACHING ONLY)

ห้ามใช้กุญแจสาธิตหรือโค้ดนี้กับเหรียญจริง
"""
import hashlib
from ec_teach import point_mul, pubkey_bytes

try:                                   # OpenSSL 3 อาจไม่มี ripemd160
    hashlib.new("ripemd160")
    def ripemd160(b): return hashlib.new("ripemd160", b).digest()
except ValueError:
    from ripemd160_teach import ripemd160


def sha256(b):
    return hashlib.sha256(b).digest()


def hash160(b):
    """HASH160 = RIPEMD160(SHA256(b)) ได้ 20 ไบต์"""
    return ripemd160(sha256(b))


B58 = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"


def base58check(version: bytes, payload: bytes) -> str:
    data = version + payload
    checksum = sha256(sha256(data))[:4]        # 4 ไบต์แรกของ SHA256d
    data += checksum
    num = int.from_bytes(data, "big")
    out = ""
    while num > 0:
        num, r = divmod(num, 58)
        out = B58[r] + out
    zeros = len(data) - len(data.lstrip(b"\x00"))
    return "1" * zeros + out                   # ไบต์ 0x00 นำหน้า เขียนเป็น "1"


# ---- Bech32 / Bech32m ตามโค้ดอ้างอิงของ BIP173 และ BIP350
CHARSET = "qpzry9x8gf2tvdw0s3jn54khce6mua7l"
BECH32, BECH32M = 1, 0x2BC830A3


def bech32_polymod(values):
    gen = [0x3B6A57B2, 0x26508E6D, 0x1EA119FA, 0x3D4233DD, 0x2A1462B3]
    chk = 1
    for v in values:
        top = chk >> 25
        chk = (chk & 0x1FFFFFF) << 5 ^ v
        for i in range(5):
            chk ^= gen[i] if (top >> i) & 1 else 0
    return chk


def hrp_expand(hrp):
    return [ord(c) >> 5 for c in hrp] + [0] + [ord(c) & 31 for c in hrp]


def convertbits(data, frombits, tobits):
    acc = bits = 0
    out = []
    for b in data:
        acc = (acc << frombits) | b
        bits += frombits
        while bits >= tobits:
            bits -= tobits
            out.append((acc >> bits) & ((1 << tobits) - 1))
    if bits:
        out.append((acc << (tobits - bits)) & ((1 << tobits) - 1))
    return out


def segwit_address(hrp, witver, program: bytes):
    data = [witver] + convertbits(program, 8, 5)
    const = BECH32 if witver == 0 else BECH32M
    pm = bech32_polymod(hrp_expand(hrp) + data + [0] * 6) ^ const
    checksum = [(pm >> 5 * (5 - i)) & 31 for i in range(6)]
    return hrp + "1" + "".join(CHARSET[d] for d in data + checksum)


if __name__ == "__main__":
    k = 1                                       # กุญแจสาธิต ห้ามใช้กับเหรียญจริง
    K = pubkey_bytes(point_mul(k))              # กุญแจสาธารณะแบบบีบอัด 33 ไบต์
    h = hash160(K)
    print("กุญแจสาธารณะ :", K.hex())
    print("HASH160      :", h.hex())
    print("P2PKH        :", base58check(b"\x00", h))
    print("P2WPKH       :", segwit_address("bc", 0, h))
    print("P2PKH regtest:", base58check(b"\x6f", h))
    print("P2WPKH regtest:", segwit_address("bcrt", 0, h))
