import hashlib
import hmac
from ec import N, point_mul, point_add, ser_p, lift_x, hash160, b58check_encode

HARDENED = 0x80000000
VERSIONS = {"xprv": 0x0488ADE4, "xpub": 0x0488B21E,   # เครือข่ายหลัก
            "tprv": 0x04358394, "tpub": 0x043587CF}   # testnet/signet/regtest

def master_key(seed: bytes):
    """กุญแจหลัก: HMAC-SHA512 ด้วยกุญแจ "Bitcoin seed" แล้วแบ่งครึ่ง"""
    I = hmac.new(b"Bitcoin seed", seed, hashlib.sha512).digest()
    return int.from_bytes(I[:32], "big"), I[32:]          # (กุญแจส่วนตัว, chain code)

def ckd_priv(k: int, c: bytes, i: int):
    """กุญแจส่วนตัวแม่ → กุญแจส่วนตัวลูกลำดับที่ i"""
    if i >= HARDENED:                                     # hardened: ใช้กุญแจส่วนตัวแม่
        data = b"\x00" + k.to_bytes(32, "big") + i.to_bytes(4, "big")
    else:                                                 # normal: ใช้กุญแจสาธารณะแม่
        data = ser_p(point_mul(k)) + i.to_bytes(4, "big")
    I = hmac.new(c, data, hashlib.sha512).digest()
    return (int.from_bytes(I[:32], "big") + k) % N, I[32:]

def ckd_pub(K: bytes, c: bytes, i: int):
    """กุญแจสาธารณะแม่ → กุญแจสาธารณะลูก (ทำได้เฉพาะ normal)"""
    if i >= HARDENED:
        raise ValueError("hardened derivation ต้องใช้กุญแจส่วนตัว")
    I = hmac.new(c, K + i.to_bytes(4, "big"), hashlib.sha512).digest()
    child = point_add(point_mul(int.from_bytes(I[:32], "big")), lift_x(K))
    return ser_p(child), I[32:]

def serialize(kind, depth, parent_fpr, index, chain, key_bytes):
    """จัดรูปกุญแจขยาย 78 ไบต์ แล้วเข้ารหัส Base58Check"""
    data = (VERSIONS[kind].to_bytes(4, "big") + bytes([depth]) + parent_fpr
            + index.to_bytes(4, "big") + chain + key_bytes)
    return b58check_encode(data)

def derive(seed: bytes, path: str, kind="xprv"):
    """เดินตามเส้นทาง เช่น "m/0h/1" แล้วคืนกุญแจขยายทั้งแบบส่วนตัวและสาธารณะ"""
    k, c = master_key(seed)
    depth, fpr, index = 0, bytes(4), 0
    for part in path.split("/")[1:]:
        index = int(part.rstrip("h'")) + (HARDENED if part[-1] in "h'" else 0)
        fpr = hash160(ser_p(point_mul(k)))[:4]            # ลายนิ้วมือของกุญแจแม่
        k, c = ckd_priv(k, c, index)
        depth += 1
    pub = "xpub" if kind == "xprv" else "tpub"
    return (serialize(kind, depth, fpr, index, c, b"\x00" + k.to_bytes(32, "big")),
            serialize(pub, depth, fpr, index, c, ser_p(point_mul(k))))

if __name__ == "__main__":
    seed = bytes.fromhex("000102030405060708090a0b0c0d0e0f")   # เวกเตอร์ทดสอบชุดที่ 1 ของ BIP32
    expected_xpub = {   # ค่าที่เผยแพร่ใน BIP32 สำหรับเส้นทางเหล่านี้
        "m": "xpub661MyMwAqRbcFtXgS5sYJABqqG9YLmC4Q1Rdap9gSE8NqtwybGhePY2gZ29ESFjqJoCu1Rupje8YtGqsefD265TMg7usUDFdp6W1EGMcet8",
        "m/0h": "xpub68Gmy5EdvgibQVfPdqkBBCHxA5htiqg55crXYuXoQRKfDBFA1WEjWgP6LHhwBZeNK1VTsfTFUHCdrfp1bgwQ9xv5ski8PX9rL2dZXvgGDnw",
        "m/0h/1": "xpub6ASuArnXKPbfEwhqN6e3mwBcDTgzisQN1wXN9BJcM47sSikHjJf3UFHKkNAWbWMiGj7Wf5uMash7SyYq527Hqck2AxYysAA7xmALppuCkwQ"}
    for path in ["m", "m/0h", "m/0h/1"]:
        xprv, xpub = derive(seed, path)
        print(path, "ตรงกับ BIP32:", xpub == expected_xpub[path])
        print("  ", xprv)
        print("  ", xpub)
