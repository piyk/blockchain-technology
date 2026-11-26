import hashlib
import sys

def sha256d(b: bytes) -> bytes:
    return hashlib.sha256(hashlib.sha256(b).digest()).digest()

class Reader:
    """อ่านไบต์ทีละฟิลด์ และจำว่าแต่ละฟิลด์อยู่ในส่วน witness หรือไม่ (เพื่อคิด weight)"""
    def __init__(self, raw: bytes):
        self.raw, self.pos = raw, 0
        self.base = self.wit = 0                      # จำนวนไบต์ส่วนปกติ / ส่วน witness

    def take(self, n, label, witness=False):
        chunk = self.raw[self.pos:self.pos + n]
        self.pos += n
        if witness:
            self.wit += n
        else:
            self.base += n
        print(f"{chunk.hex()[:24] + ('…' if n > 12 else ''):26} {label}")
        return chunk

    def compact_size(self, label, witness=False):
        first = self.raw[self.pos]
        size = {0xfd: 3, 0xfe: 5, 0xff: 9}.get(first, 1)
        b = self.take(size, label, witness)
        return first if size == 1 else int.from_bytes(b[1:], "little")

def parse(raw: bytes):
    r = Reader(raw)
    version = int.from_bytes(r.take(4, "version"), "little")
    segwit = raw[4] == 0 and raw[5] != 0
    if segwit:
        r.take(2, "marker และ flag (มี witness)", witness=True)
    inputs = []
    for i in range(r.compact_size("จำนวนอินพุต")):
        txid = r.take(32, f"อินพุต {i}: txid ของธุรกรรมก่อนหน้า")[::-1].hex()
        vout = int.from_bytes(r.take(4, f"อินพุต {i}: vout"), "little")
        r.take(r.compact_size(f"อินพุต {i}: ความยาว scriptSig"), f"อินพุต {i}: scriptSig")
        seq = r.take(4, f"อินพุต {i}: sequence")[::-1].hex()
        inputs.append((txid, vout, seq))
    outputs = []
    for i in range(r.compact_size("จำนวนเอาต์พุต")):
        value = int.from_bytes(r.take(8, f"เอาต์พุต {i}: จำนวนเงิน (sat)"), "little")
        spk = r.take(r.compact_size(f"เอาต์พุต {i}: ความยาว scriptPubKey"),
                     f"เอาต์พุต {i}: scriptPubKey")
        outputs.append((value, spk.hex()))
    if segwit:
        for i in range(len(inputs)):
            for j in range(r.compact_size(f"witness ของอินพุต {i}: จำนวนรายการ", True)):
                r.take(r.compact_size(f"  รายการ {j}: ความยาว", True), f"  รายการ {j}", True)
    locktime = int.from_bytes(r.take(4, "locktime"), "little")
    assert r.pos == len(raw), "อ่านไม่ครบทุกไบต์"

    # txid คิดจากรูปแบบเดิม (ไม่มี marker, flag และ witness) ส่วน wtxid คิดจากทุกไบต์
    if segwit:
        wit_start = len(raw) - 4 - (r.wit - 2)
        legacy = raw[:4] + raw[6:wit_start] + raw[-4:]
    else:
        legacy = raw
    weight = r.base * 4 + r.wit
    return {"version": version, "inputs": inputs, "outputs": outputs, "locktime": locktime,
            "txid": sha256d(legacy)[::-1].hex(), "wtxid": sha256d(raw)[::-1].hex(),
            "size": len(raw), "weight": weight, "vsize": (weight + 3) // 4}

# ธุรกรรมที่อลิซจ่ายให้บ็อบ จาก Mastering Bitcoin บทที่ 6
ALICE_TX = ("01000000000101eb3ae38f27191aa5f3850dc9cad00492b88b72404f9da13569"
            "8679268041c54a0100000000ffffffff02204e0000000000002251203b41daba"
            "4c9ace578369740f15e5ec880c28279ee7f51b07dca69c7061e07068f8240100"
            "000000001600147752c165ea7be772b2c0acb7f4d6047ae6f4768e0141cf5efe"
            "2d8ef13ed0af21d4f4cb82422d6252d70324f6f4576b727b7d918e521c00b51b"
            "e739df2f899c49dc267c0ad280aca6dab0d2fa2b42a45182fc83e81713010000"
            "0000")

if __name__ == "__main__":
    tx = parse(bytes.fromhex(sys.argv[1] if len(sys.argv) > 1 else ALICE_TX))
    print()
    for key in ("txid", "wtxid", "size", "weight", "vsize"):
        print(f"{key:7}:", tx[key])
    print("ผลรวมเอาต์พุต:", sum(v for v, _ in tx["outputs"]), "sat")
