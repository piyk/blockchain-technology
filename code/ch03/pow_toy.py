import hashlib
import sys
import time

def mine(data: str, zeros: int):
    """หา nonce ที่ทำให้ SHA-256(data + nonce) ขึ้นต้นด้วยเลขศูนย์ฐานสิบหก zeros ตัว"""
    prefix = "0" * zeros
    nonce = 0
    while True:
        digest = hashlib.sha256(f"{data}{nonce}".encode()).hexdigest()
        if digest.startswith(prefix):
            return nonce, digest
        nonce += 1

data = sys.argv[1] if len(sys.argv) > 1 else "UDRU"
max_zeros = int(sys.argv[2]) if len(sys.argv) > 2 else 6
print(f"{'N':>2} {'nonce':>10} {'จำนวนครั้ง':>12} {'คาดหมาย 16^N':>14} {'เวลา (วินาที)':>14}  แฮช")
for n in range(1, max_zeros + 1):
    t0 = time.perf_counter()
    nonce, digest = mine(data, n)
    dt = time.perf_counter() - t0
    print(f"{n:>2} {nonce:>10,} {nonce + 1:>12,} {16 ** n:>14,} {dt:>14.3f}  {digest[:20]}…")
