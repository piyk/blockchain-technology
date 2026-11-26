"""script_vm.py — เครื่องประมวลผลสคริปต์บิตคอยน์แบบย่อสำหรับการเรียน (บทที่ 10)

รองรับออปโค้ดพื้นฐานที่ใช้ในบท: ตัวเลข การผลักข้อมูล OP_DUP OP_DROP OP_SWAP OP_ADD OP_SUB
OP_EQUAL OP_EQUALVERIFY OP_VERIFY OP_RETURN OP_SHA256 OP_HASH160 OP_CHECKSIG OP_CHECKSIGVERIFY
OP_CHECKMULTISIG และ OP_CHECKLOCKTIMEVERIFY พร้อมการตรวจแบบ P2SH (BIP16)

*** ข้อจำกัดที่ตั้งใจ ***
การตรวจลายมือชื่อเป็นแบบจำลอง (stub) ลายมือชื่อในโปรแกรมนี้คือไบต์ที่สร้างจากกุญแจสาธารณะ
ด้วยฟังก์ชัน fake_sig() และ OP_CHECKSIG เพียงเปรียบเทียบไบต์ ไม่ได้ตรวจ ECDSA/Schnorr จริง
(ลายมือชื่อจริงอยู่ในบทที่ 7) โปรแกรมนี้จึงใช้เพื่อดูการทำงานของสแต็กเท่านั้น ห้ามใช้ตรวจธุรกรรมจริง

วิธีใช้:  python script_vm.py [math|p2pkh|wrongkey|multisig|nodummy|p2sh|cltv|all]
"""
import hashlib
import sys

from ripemd160 import hash160

# ---------------------------------------------------------------- ออปโค้ด (ค่าจริงตาม Bitcoin Core)
OPS = {"OP_0": 0x00, "OP_PUSHDATA1": 0x4c, "OP_1NEGATE": 0x4f, "OP_NOP": 0x61, "OP_VERIFY": 0x69,
       "OP_RETURN": 0x6a, "OP_DROP": 0x75, "OP_DUP": 0x76, "OP_SWAP": 0x7c, "OP_EQUAL": 0x87,
       "OP_EQUALVERIFY": 0x88, "OP_ADD": 0x93, "OP_SUB": 0x94, "OP_SHA256": 0xa8,
       "OP_HASH160": 0xa9, "OP_CHECKSIG": 0xac, "OP_CHECKSIGVERIFY": 0xad,
       "OP_CHECKMULTISIG": 0xae, "OP_CHECKLOCKTIMEVERIFY": 0xb1}
OPS.update({f"OP_{n}": 0x50 + n for n in range(1, 17)})
NAMES_OF = {v: k for k, v in OPS.items()}

# ---------------------------------------------------------------- กุญแจตัวอย่างและลายมือชื่อจำลอง
# กุญแจสาธารณะแบบบีบอัดของกุญแจส่วนตัว 1, 2, 3 (คือจุด G, 2G, 3G บน secp256k1) ใช้เพื่อการสอนเท่านั้น
PUB = {"pubA": bytes.fromhex("0279be667ef9dcbbac55a06295ce870b07029bfcdb2dce28d959f2815b16f81798"),
       "pubB": bytes.fromhex("02c6047f9441ed7d6d3045406e95c07cd85c778e4b8cef3ca7abac09b95c709ee5"),
       "pubC": bytes.fromhex("02f9308a019258c31049344f85f89d5229b531c845836f99b08601f113bce036f9")}


def fake_sig(pub: bytes) -> bytes:
    """ลายมือชื่อจำลอง (stub) ของเจ้าของกุญแจ pub — ไม่ใช่ ECDSA"""
    return b"SIG" + hashlib.sha256(pub).digest()[:8]


def check_sig_stub(sig: bytes, pub: bytes) -> bool:
    """แทน OP_CHECKSIG จริง: ถือว่าถูกต้องเมื่อ sig ตรงกับ fake_sig(pub) เท่านั้น"""
    return sig == fake_sig(pub)


DATA = dict(PUB)
DATA.update({"sig" + k[3:]: fake_sig(v) for k, v in PUB.items()})          # sigA sigB sigC
DATA.update({"hash" + k[3:]: hash160(v) for k, v in PUB.items()})          # hashA hashB hashC
LABEL = {v: k for k, v in DATA.items()}

# ---------------------------------------------------------------- ตัวเลขแบบสคริปต์ (little-endian มีบิตเครื่องหมาย)
def num_encode(n: int) -> bytes:
    if n == 0:
        return b""
    neg, n = n < 0, abs(n)
    out = bytearray()
    while n:
        out.append(n & 0xff)
        n >>= 8
    if out[-1] & 0x80:
        out.append(0x80 if neg else 0)
    elif neg:
        out[-1] |= 0x80
    return bytes(out)


def num_decode(b: bytes) -> int:
    if not b:
        return 0
    n = int.from_bytes(b, "little")
    if b[-1] & 0x80:
        return -(n & ~(0x80 << (8 * (len(b) - 1))))
    return n


def is_true(b: bytes) -> bool:
    return any(b[:-1]) or (bool(b) and b[-1] not in (0, 0x80))

# ---------------------------------------------------------------- แปลงข้อความ <-> ไบต์ของสคริปต์จริง
def assemble(text: str) -> bytes:
    """แปลงสคริปต์รูปข้อความ เช่น 'OP_DUP OP_HASH160 <hashA> ...' เป็นไบต์ตามรูปแบบจริง"""
    out = bytearray()
    for tok in text.split():
        if tok in OPS:
            out.append(OPS[tok])
            continue
        if tok.startswith("<") and tok.endswith(">"):
            name = tok[1:-1]
            data = DATA[name] if name in DATA else bytes.fromhex(name)
        else:
            n = int(tok)
            if n == 0 or -1 <= n <= 16:
                out.append(0x00 if n == 0 else 0x4f if n == -1 else 0x50 + n)
                continue
            data = num_encode(n)
        if len(data) <= 75:
            out.append(len(data))
        else:
            out += bytes([OPS["OP_PUSHDATA1"], len(data)])
        out += data
    return bytes(out)


def parse(script: bytes):
    """แยกไบต์ของสคริปต์เป็นรายการ (ออปโค้ด, ข้อมูล)"""
    i, ops = 0, []
    while i < len(script):
        op = script[i]
        i += 1
        if 1 <= op <= 75:
            ops.append((op, script[i:i + op]))
            i += op
        elif op == OPS["OP_PUSHDATA1"]:
            n = script[i]
            ops.append((op, script[i + 1:i + 1 + n]))
            i += 1 + n
        else:
            ops.append((op, None))
    return ops


def show(item: bytes) -> str:
    if item in LABEL:
        return LABEL[item]
    if len(item) <= 4:
        return str(num_decode(item))
    return item.hex()[:8] + "…"


def show_op(op, data) -> str:
    if data is not None:
        return f"<{show(data)}>"
    return NAMES_OF.get(op, hex(op))

# ---------------------------------------------------------------- เครื่องประมวลผล
class ScriptError(Exception):
    pass


def execute(script: bytes, stack: list, ctx: dict, trace: list):
    for op, data in parse(script):
        name = show_op(op, data)
        if data is not None:
            stack.append(data)
        elif op == 0x00:
            stack.append(b"")
        elif op == 0x4f or 0x51 <= op <= 0x60:
            stack.append(num_encode(-1 if op == 0x4f else op - 0x50))
        elif op == OPS["OP_NOP"]:
            pass
        elif op == OPS["OP_RETURN"]:
            raise ScriptError("OP_RETURN: หยุดทันที เอาต์พุตนี้ใช้จ่ายไม่ได้")
        else:
            need = {"OP_DROP": 1, "OP_DUP": 1, "OP_VERIFY": 1, "OP_SWAP": 2, "OP_EQUAL": 2,
                    "OP_EQUALVERIFY": 2, "OP_ADD": 2, "OP_SUB": 2, "OP_SHA256": 1, "OP_HASH160": 1,
                    "OP_CHECKSIG": 2, "OP_CHECKSIGVERIFY": 2, "OP_CHECKLOCKTIMEVERIFY": 1}.get(name, 1)
            if len(stack) < need:
                raise ScriptError(f"{name}: สแต็กมีข้อมูลไม่พอ")
            if name == "OP_DUP":
                stack.append(stack[-1])
            elif name == "OP_DROP":
                stack.pop()
            elif name == "OP_SWAP":
                stack[-1], stack[-2] = stack[-2], stack[-1]
            elif name in ("OP_ADD", "OP_SUB"):
                b, a = num_decode(stack.pop()), num_decode(stack.pop())
                stack.append(num_encode(a + b if name == "OP_ADD" else a - b))
            elif name in ("OP_EQUAL", "OP_EQUALVERIFY"):
                b, a = stack.pop(), stack.pop()
                stack.append(num_encode(1 if a == b else 0))
            elif name == "OP_SHA256":
                stack.append(hashlib.sha256(stack.pop()).digest())
            elif name == "OP_HASH160":
                stack.append(hash160(stack.pop()))
            elif name in ("OP_CHECKSIG", "OP_CHECKSIGVERIFY"):
                pub, sig = stack.pop(), stack.pop()
                stack.append(num_encode(1 if check_sig_stub(sig, pub) else 0))
            elif name == "OP_CHECKMULTISIG":
                checkmultisig(stack)
            elif name == "OP_CHECKLOCKTIMEVERIFY":
                checklocktime(stack[-1], ctx)
            elif name != "OP_VERIFY":
                raise ScriptError(f"ไม่รองรับออปโค้ด {name}")
            if name.endswith("VERIFY") and name != "OP_CHECKLOCKTIMEVERIFY":
                if not is_true(stack.pop()):
                    trace.append((name, list(stack)))
                    raise ScriptError(f"{name}: ผลเป็น FALSE สคริปต์ล้มเหลว")
        trace.append((name, list(stack)))


def checkmultisig(stack):
    """ทำตามกฎจริง รวมถึงการดึงค่าเกินมา 1 ค่า (dummy) ซึ่งต้องเป็นค่าว่างตาม BIP147"""
    def pop(what):
        if not stack:
            raise ScriptError(f"OP_CHECKMULTISIG: สแต็กว่างขณะดึง{what}")
        return stack.pop()
    k = num_decode(pop("จำนวนกุญแจ k"))
    keys = [pop("กุญแจสาธารณะ") for _ in range(k)][::-1]
    t = num_decode(pop("จำนวนลายมือชื่อ t"))
    sigs = [pop("ลายมือชื่อ") for _ in range(t)][::-1]
    dummy = pop("ค่า dummy")
    if dummy != b"":
        raise ScriptError("OP_CHECKMULTISIG: ค่า dummy ต้องเป็นค่าว่าง (BIP147)")
    i = 0                                   # ไล่จับคู่ลายมือชื่อกับกุญแจตามลำดับ
    for key in keys:
        if i < len(sigs) and check_sig_stub(sigs[i], key):
            i += 1
    stack.append(num_encode(1 if i == len(sigs) else 0))


def checklocktime(top: bytes, ctx: dict):
    """เงื่อนไขของ BIP65 (ไม่ดึงค่าออกจากสแต็ก)"""
    n, lt = num_decode(top), ctx.get("locktime", 0)
    if n < 0:
        raise ScriptError("CLTV: ค่าติดลบ")
    if (n < 500_000_000) != (lt < 500_000_000):
        raise ScriptError("CLTV: ชนิดของ locktime ไม่ตรงกัน (ความสูงบล็อก/เวลา)")
    if n > lt:
        raise ScriptError(f"CLTV: ยังไม่ถึงเวลา ต้องการ {n} แต่ nLockTime ของธุรกรรมคือ {lt}")
    if ctx.get("sequence", 0xfffffffe) == 0xffffffff:
        raise ScriptError("CLTV: nSequence ของอินพุตเป็น 0xffffffff")


def verify(script_sig: str, script_pubkey: str, ctx=None, title=""):
    """ตรวจอินพุต: รัน scriptSig ก่อน แล้วนำสแต็กไปรัน scriptPubKey (แยกกันตั้งแต่ปี 2010)"""
    ctx = ctx or {}
    sig_b, spk_b = assemble(script_sig), assemble(script_pubkey)
    print(f"=== {title}")
    print(f"scriptSig   : {script_sig}")
    print(f"scriptPubKey: {script_pubkey}")
    trace, stack, ok, err = [], [], False, None
    try:
        execute(sig_b, stack, ctx, trace)
        copy = list(stack)
        execute(spk_b, stack, ctx, trace)
        ok = bool(stack) and is_true(stack[-1])
        p2sh = spk_b[:2] == bytes([0xa9, 20]) and spk_b[-1:] == b"\x87" and len(spk_b) == 23
        if ok and p2sh:                     # BIP16: รัน redeem script ด้วยสแต็กที่เหลือ
            redeem = copy.pop()
            trace.append(("-- รัน redeem script --", list(copy)))
            stack = copy
            execute(redeem, stack, ctx, trace)
            ok = bool(stack) and is_true(stack[-1])
    except ScriptError as e:
        err = str(e)
    for n, (name, st) in enumerate(trace, 1):
        print(f"{n:>3}  {name:<24} [{', '.join(show(x) for x in st)}]")
    print("ผล:", "ถูกต้อง ใช้จ่ายได้" if ok else f"ล้มเหลว — {err or 'ค่าบนสุดเป็น FALSE'}")
    print()
    return ok


def demo(which):
    p2pkh = "OP_DUP OP_HASH160 <hashA> OP_EQUALVERIFY OP_CHECKSIG"
    multi = "2 <pubA> <pubB> <pubC> 3 OP_CHECKMULTISIG"
    if which in ("math", "all"):
        verify("2", "3 OP_ADD 5 OP_EQUAL", title="สคริปต์เลขคณิต")
    if which in ("p2pkh", "all"):
        print("hashA = HASH160(pubA) =", DATA["hashA"].hex())
        verify("<sigA> <pubA>", p2pkh, title="P2PKH: อลิซใช้จ่ายด้วยกุญแจของตน")
    if which in ("wrongkey", "all"):
        verify("<sigB> <pubB>", p2pkh, title="P2PKH: บ็อบพยายามใช้กุญแจของตนเอง")
    if which in ("multisig", "all"):
        verify("OP_0 <sigA> <sigC>", multi, title="multisig 2-of-3 (มี dummy OP_0)")
    if which in ("nodummy", "all"):
        verify("<sigA> <sigC>", multi, title="multisig 2-of-3 (ลืม dummy)")
    if which in ("p2sh", "all"):
        redeem = assemble(multi)
        print("redeem script (hex) =", redeem.hex())
        print("HASH160(redeem)     =", hash160(redeem).hex())
        verify(f"OP_0 <sigA> <sigC> <{redeem.hex()}>", f"OP_HASH160 <{hash160(redeem).hex()}> OP_EQUAL",
               title="P2SH ห่อ multisig 2-of-3")
    if which in ("cltv", "all"):
        lock = "500 OP_CHECKLOCKTIMEVERIFY OP_DROP <pubA> OP_CHECKSIG"
        verify("<sigA>", lock, {"locktime": 499}, title="CLTV: nLockTime = 499")
        verify("<sigA>", lock, {"locktime": 500}, title="CLTV: nLockTime = 500")


if __name__ == "__main__":
    demo(sys.argv[1] if len(sys.argv) > 1 else "all")
