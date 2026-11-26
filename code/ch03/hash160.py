import hashlib
from ripemd160 import ripemd160      # ใช้ hashlib ถ้ามี มิฉะนั้นใช้โค้ด Python ล้วน

def sha256d(data: bytes) -> bytes:
    return hashlib.sha256(hashlib.sha256(data).digest()).digest()

def hash160(data: bytes) -> bytes:
    """HASH160 = RIPEMD-160(SHA-256(data)) ได้ค่า 20 ไบต์"""
    return ripemd160(hashlib.sha256(data).digest())

# กุญแจสาธารณะ (แบบไม่บีบอัด 65 ไบต์) ในธุรกรรมคอยน์เบสของบล็อกปฐมกาล
pubkey = bytes.fromhex(
    "04678afdb0fe5548271967f1a67130b7105cd6a828e03909a67962e0ea1f61deb6"
    "49f6bc3f4cef38c4f35504e51ec112de5c384df7ba0b8d578a4c702b6bf11d5f")
print("กุญแจสาธารณะ :", len(pubkey), "ไบต์")
print("SHA-256      :", hashlib.sha256(pubkey).hexdigest())
print("SHA256d      :", sha256d(pubkey).hex())
print("HASH160      :", hash160(pubkey).hex(), f"({len(hash160(pubkey))} ไบต์)")
