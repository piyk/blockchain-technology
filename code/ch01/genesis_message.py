"""ถอดข้อความที่ Satoshi Nakamoto ฝังไว้ในธุรกรรมคอยน์เบสของบล็อกปฐมกาล

ใช้ได้ 2 แบบ
    python genesis_message.py               # ใช้ค่า coinbase ที่บันทึกไว้ในโปรแกรม
    python genesis_message.py <ค่าฐานสิบหก>  # ใช้ค่าที่คัดลอกจาก getblock ของผู้อ่านเอง
"""
import sys

if hasattr(sys.stdout, "reconfigure"):      # ให้พิมพ์ภาษาไทยได้บนคอนโซลทุกระบบ
    sys.stdout.reconfigure(encoding="utf-8")

# ฟิลด์ "coinbase" ของอินพุตในธุรกรรมแรกของบล็อกปฐมกาล (ค่าเดียวกันทั้ง mainnet และ regtest)
COINBASE_HEX = (
    "04ffff001d0104455468652054696d65732030332f4a616e2f32303039"
    "204368616e63656c6c6f72206f6e206272696e6b206f66207365636f6e64"
    "206261696c6f757420666f722062616e6b73"
)

data = bytes.fromhex(sys.argv[1] if len(sys.argv) > 1 else COINBASE_HEX)
print("จำนวนไบต์:", len(data))

# วิธีที่ 1: แปลงทุกไบต์เป็นอักขระ ASCII ไบต์ที่พิมพ์ไม่ได้แสดงเป็นจุด
print("ASCII    :", "".join(chr(b) if 32 <= b < 127 else "." for b in data))

# วิธีที่ 2: แยกตามคำสั่ง push ไบต์นำหน้าแต่ละช่วงบอกจำนวนไบต์ที่ตามมา (ค่า 1–75)
i = 0
while i < len(data):
    n = data[i]
    chunk = data[i + 1:i + 1 + n]
    shown = chunk.hex() if n <= 8 else chunk[:8].hex() + "…"
    print(f"push {n:2d} ไบต์: {shown}")
    i += 1 + n

print("ข้อความ  :", chunk.decode("ascii"))
