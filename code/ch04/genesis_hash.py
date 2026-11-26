import hashlib
import struct

def sha256d(data: bytes) -> bytes:
    """แฮช SHA-256 สองรอบ (double SHA-256)"""
    return hashlib.sha256(hashlib.sha256(data).digest()).digest()

# ฟิลด์ทั้ง 6 ของส่วนหัวบล็อกปฐมกาล (ค่าที่มนุษย์อ่าน แฮชเขียนแบบ big-endian)
version = 1
prev_hash = "00" * 32
merkle_root = "4a5e1e4baab89f3a32518a88c31bc87f618f76673e2cc77ab2127b7afdeda33b"
timestamp = 1231006505          # 2009-01-03 18:15:05 UTC
bits = 0x1d00ffff
nonce = 2083236893

# ประกอบเป็น 80 ไบต์: ตัวเลขเป็น little-endian และกลับลำดับไบต์ของแฮช
header = (struct.pack("<I", version)
          + bytes.fromhex(prev_hash)[::-1]
          + bytes.fromhex(merkle_root)[::-1]
          + struct.pack("<III", timestamp, bits, nonce))

print("ขนาดส่วนหัว:", len(header), "ไบต์")
print("แฮชบล็อก   :", sha256d(header)[::-1].hex())
