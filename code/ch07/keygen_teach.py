"""keygen_teach.py — สุ่มกุญแจส่วนตัวแล้วแปลงเป็นกุญแจสาธารณะ WIF และแอดเดรส (TEACHING ONLY)

ใช้งาน:
    python keygen_teach.py            สุ่มกุญแจใหม่สำหรับ regtest (ปฏิบัติการที่ 7)
    python keygen_teach.py --demo     ใช้กุญแจตัวอย่างจาก Mastering Bitcoin เพื่อให้ผลซ้ำได้

ใช้กับเครือข่ายทดสอบเท่านั้น ห้ามนำกุญแจที่สร้างด้วยโค้ดสอนนี้ไปรับเหรียญจริง
"""
import secrets
import sys
from ec_teach import n, point_mul, pubkey_bytes
from address_teach import hash160, base58check, segwit_address

if "--demo" in sys.argv:
    k = 0x1E99423A4ED27608A15A2616A2B0E9E52CED330AC530EDCC32C8FFC6A526AEDD
else:
    k = 1 + secrets.randbelow(n - 1)          # สุ่มในช่วง 1 ถึง n − 1 จากแหล่งสุ่มของระบบปฏิบัติการ

K = pubkey_bytes(point_mul(k))                 # กุญแจสาธารณะแบบบีบอัด 33 ไบต์
h = hash160(K)
kb = k.to_bytes(32, "big")
print("กุญแจส่วนตัว (hex) :", kb.hex())
print("WIF mainnet        :", base58check(b"\x80", kb + b"\x01"))
print("WIF testnet/regtest:", base58check(b"\xef", kb + b"\x01"))
print("กุญแจสาธารณะ       :", K.hex())
print("HASH160            :", h.hex())
print("P2PKH mainnet      :", base58check(b"\x00", h))
print("P2WPKH mainnet     :", segwit_address("bc", 0, h))
print("P2PKH regtest      :", base58check(b"\x6f", h))
print("P2WPKH regtest     :", segwit_address("bcrt", 0, h))
