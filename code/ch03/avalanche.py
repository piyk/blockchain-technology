import hashlib
import sys

def bits_differ(a: bytes, b: bytes) -> int:
    """นับจำนวนบิตที่ต่างกันระหว่างค่าแฮช 2 ค่า (Hamming distance)"""
    return bin(int.from_bytes(a, "big") ^ int.from_bytes(b, "big")).count("1")

m1 = sys.argv[1] if len(sys.argv) > 2 else "Alice pays Bob 1 BTC"
m2 = sys.argv[2] if len(sys.argv) > 2 else "Alice pays Bob 3 BTC"
h1 = hashlib.sha256(m1.encode()).digest()
h2 = hashlib.sha256(m2.encode()).digest()
print("ข้อความ 1:", m1)
print("แฮช 1    :", h1.hex())
print("ข้อความ 2:", m2)
print("แฮช 2    :", h2.hex())
print("บิตของข้อความที่ต่างกัน:", bits_differ(m1.encode(), m2.encode()) if len(m1) == len(m2) else "-")
print("บิตของแฮชที่ต่างกัน   :", bits_differ(h1, h2), "จาก 256 บิต")
