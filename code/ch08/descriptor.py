from ec import point_mul, ser_p, hash160, segwit_v0_address, b58check_decode
from bip32 import master_key, derive, ckd_pub
from bip39_seed import mnemonic_to_seed

# ---------- checksum ของ descriptor (BIP380) ----------
INPUT_CHARSET = ("0123456789()[],'/*abcdefgh@:$%{}IJKLMNOPQRSTUVWXYZ&+-.;<=>?!^_|~"
                 "ijklmnopqrstuvwxyzABCDEFGH`#\"\\ ")
CHECKSUM_CHARSET = "qpzry9x8gf2tvdw0s3jn54khce6mua7l"

def _polymod(c, val):
    c0 = c >> 35
    c = ((c & 0x7FFFFFFFF) << 5) ^ val
    for bit, g in enumerate([0xF5DEE51989, 0xA9FDCA3312, 0x1BAB10E32D,
                             0x3706B1677A, 0x644D626FFD]):
        if c0 >> bit & 1:
            c ^= g
    return c

def descsum(desc: str) -> str:
    c, cls, clscount = 1, 0, 0
    for ch in desc:
        pos = INPUT_CHARSET.find(ch)
        c = _polymod(c, pos & 31)
        cls = cls * 3 + (pos >> 5)
        clscount += 1
        if clscount == 3:
            c, cls, clscount = _polymod(c, cls), 0, 0
    if clscount:
        c = _polymod(c, cls)
    for _ in range(8):
        c = _polymod(c, 0)
    c ^= 1
    return desc + "#" + "".join(CHECKSUM_CHARSET[(c >> (5 * (7 - i))) & 31] for i in range(8))

if __name__ == "__main__":
    print("ตรวจกับ BIP380 :", descsum("raw(deadbeef)"), "(ต้องได้ #89f8spxm)")

    # วอลเล็ตตัวอย่างจากเวกเตอร์ทดสอบ BIP39 (abandon ... about + passphrase TREZOR)
    words = " ".join(["abandon"] * 11 + ["about"])
    seed = mnemonic_to_seed(words, "TREZOR")
    print("กุญแจหลัก      :", derive(seed, "m")[0])
    k, _ = master_key(seed)
    fpr = hash160(ser_p(point_mul(k)))[:4].hex()          # ลายนิ้วมือของกุญแจหลัก
    print("ลายนิ้วมือ      :", fpr)

    # บัญชี P2WPKH ตาม BIP84 บน regtest: m/84h/1h/0h (coin type 1 = เครือข่ายทดสอบ)
    _, tpub = derive(seed, "m/84h/1h/0h", kind="tprv")
    for branch in (0, 1):                                  # 0 = รับเงิน, 1 = เงินทอน
        print(descsum(f"wpkh([{fpr}/84h/1h/0h]{tpub}/{branch}/*)"))

    # deriveaddresses: ไล่กุญแจสาธารณะลูกจาก tpub ได้โดยไม่ต้องใช้กุญแจส่วนตัวเลย
    raw = b58check_decode(tpub)
    chain, K = raw[13:45], raw[45:78]
    K0, c0 = ckd_pub(K, chain, 0)                          # .../0  (สายรับเงิน)
    for i in range(3):
        Ki, _ = ckd_pub(K0, c0, i)                         # .../0/i
        print(f"แอดเดรสลำดับ {i} :", segwit_v0_address("bcrt", hash160(Ki)))
