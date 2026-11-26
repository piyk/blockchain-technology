import hashlib
import sys

def bits_differ(a: bytes, b: bytes) -> int:
    return bin(int.from_bytes(a, "big") ^ int.from_bytes(b, "big")).count("1")

msg = (sys.argv[1] if len(sys.argv) > 1 else "IT25309").encode()
base = hashlib.sha256(msg).digest()
results = []
for i in range(len(msg) * 8):              # พลิกบิตของข้อความทีละบิต
    flipped = bytearray(msg)
    flipped[i // 8] ^= 1 << (7 - i % 8)
    results.append(bits_differ(base, hashlib.sha256(bytes(flipped)).digest()))
print("ข้อความ          :", msg.decode())
print("จำนวนการทดลอง    :", len(results))
print("บิตที่ต่าง ต่ำสุด :", min(results))
print("บิตที่ต่าง สูงสุด :", max(results))
print("บิตที่ต่าง เฉลี่ย :", round(sum(results) / len(results), 1), "จาก 256")
