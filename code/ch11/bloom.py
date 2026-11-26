# Bloom filter ขนาดเล็กเพื่อการเรียน (แนวคิดเดียวกับ BIP37 แต่ใช้ SHA-256 แทน MurmurHash3)
import hashlib
import math

N_BITS, N_HASH = 32, 3          # m = ขนาดบิตอาร์เรย์, k = จำนวนฟังก์ชันแฮช

def positions(item: str):
    """หาตำแหน่งบิต N_HASH ตำแหน่งของ item"""
    return [int.from_bytes(hashlib.sha256(f"{i}:{item}".encode()).digest()[:4], "big") % N_BITS
            for i in range(N_HASH)]

def add(bits, item):
    for p in positions(item):
        bits[p] = 1

def maybe_contains(bits, item):
    return all(bits[p] for p in positions(item))

def theory(n, m=N_BITS, k=N_HASH):
    """อัตราผลบวกลวงโดยประมาณ (1 - e^(-kn/m))^k"""
    return (1 - math.exp(-k * n / m)) ** k

bits = [0] * N_BITS
wallet = ["addr-alice-1", "addr-alice-2"]        # แอดเดรสที่วอลเล็ตสนใจ
for a in wallet:
    print(f"{a}: ตำแหน่ง {positions(a)}")
    add(bits, a)
print("ตัวกรอง:", "".join(map(str, bits)))
print("แอดเดรสของวอลเล็ตผ่านตัวกรอง:", all(maybe_contains(bits, a) for a in wallet))

others = [f"addr-other-{i}" for i in range(10_000)]  # แอดเดรสของคนอื่น
fp = sum(maybe_contains(bits, a) for a in others)
print(f"แอดเดรสอื่นที่ผ่านโดยบังเอิญ: {fp} จาก {len(others)} ({fp / len(others):.2%})")
print(f"ค่าจากสูตรเมื่อ n=2: {theory(2):.2%}")

for n in (5, 10, 20):                             # ใส่แอดเดรสมากขึ้นในตัวกรองขนาดเดิม
    b = [0] * N_BITS
    for i in range(n):
        add(b, f"addr-alice-{i}")
    fp = sum(maybe_contains(b, a) for a in others)
    print(f"n={n:2d}: บิตที่เป็น 1 = {sum(b):2d}/{N_BITS}  ผลบวกลวงจริง {fp / len(others):6.2%}"
          f"  จากสูตร {theory(n):6.2%}")
