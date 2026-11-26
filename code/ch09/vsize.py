import math

# ขนาดโดยประมาณของแต่ละส่วน (ไบต์) แยกส่วนปกติกับส่วน witness
OVERHEAD = {"base": 4 + 1 + 1 + 4, "witness": 2}   # version, จำนวนอินพุต, จำนวนเอาต์พุต, locktime / marker+flag
INPUT_P2WPKH = {"base": 32 + 4 + 1 + 4,            # outpoint, ความยาว scriptSig (0), sequence
                "witness": 1 + (1 + 72) + (1 + 33)} # จำนวนรายการ, ลายมือชื่อ, กุญแจสาธารณะ
OUTPUT = {"p2wpkh": 8 + 1 + 22, "p2tr": 8 + 1 + 34, "p2pkh": 8 + 1 + 25}

def estimate(n_in: int, outputs: list):
    base = OVERHEAD["base"] + n_in * INPUT_P2WPKH["base"] + sum(OUTPUT[o] for o in outputs)
    wit = OVERHEAD["witness"] + n_in * INPUT_P2WPKH["witness"]
    weight = base * 4 + wit
    return base, wit, weight, math.ceil(weight / 4)

if __name__ == "__main__":
    for n_in, outs in [(1, ["p2wpkh", "p2wpkh"]), (2, ["p2wpkh", "p2wpkh"]), (1, ["p2tr", "p2wpkh"])]:
        base, wit, weight, vsize = estimate(n_in, outs)
        print(f"{n_in} อินพุต {len(outs)} เอาต์พุต {outs}: ส่วนปกติ {base} ไบต์, "
              f"witness {wit} ไบต์, weight {weight} WU, vsize {vsize} vB, "
              f"ค่าธรรมเนียมที่ 10 sat/vB = {vsize * 10} sat")
