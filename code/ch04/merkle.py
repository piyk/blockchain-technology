import hashlib

def sha256d(data: bytes) -> bytes:
    return hashlib.sha256(hashlib.sha256(data).digest()).digest()

def merkle_root(txids_hex):
    """คำนวณ Merkle root จากรายการ txid (ฐานสิบหกแบบที่แสดงในโปรแกรม)"""
    level = [bytes.fromhex(t)[::-1] for t in txids_hex]   # แปลงเป็นลำดับไบต์ภายใน
    while len(level) > 1:
        if len(level) % 2 == 1:                             # จำนวนคี่: ทำสำเนาตัวสุดท้าย
            level.append(level[-1])
        level = [sha256d(level[i] + level[i + 1]) for i in range(0, len(level), 2)]
    return level[0][::-1].hex()

# บล็อกความสูง 170 มี 2 ธุรกรรม (ธุรกรรมคอยน์เบส และการโอนบิตคอยน์ครั้งแรก)
txids = [
    "b1fea52486ce0c62bb442b530a3f0132b826c74e473d1f2c220bfa78111c5082",
    "f4184fc596403b9d638783cf57adfe4c75c605f6356fbc91338530e9831e9e16",
]
if __name__ == "__main__":
    print(merkle_root(txids))
