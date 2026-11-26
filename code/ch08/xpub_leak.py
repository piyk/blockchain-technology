import hashlib
import hmac
from ec import N, point_mul, ser_p
from bip32 import master_key, ckd_priv

# สถานการณ์: ผู้โจมตีได้ xpub ของบัญชี (กุญแจสาธารณะแม่ K + chain code c)
# และได้กุญแจส่วนตัวลูกแบบ normal มา 1 ดอก (เช่น ผู้ใช้ส่งออกกุญแจของแอดเดรสหนึ่ง)
seed = bytes.fromhex("000102030405060708090a0b0c0d0e0f")
k_parent, c_parent = master_key(seed)          # ความลับที่ผู้โจมตีไม่ควรรู้
K_parent = ser_p(point_mul(k_parent))          # ส่วนหนึ่งของ xpub (เปิดเผย)
k_child5, _ = ckd_priv(k_parent, c_parent, 5)  # กุญแจส่วนตัวลูกลำดับที่ 5 ที่รั่วออกไป

# ผู้โจมตีคำนวณ IL เองได้ เพราะ normal derivation ใช้เพียง K แม่ c แม่ และเลขลำดับ
I = hmac.new(c_parent, K_parent + (5).to_bytes(4, "big"), hashlib.sha512).digest()
IL = int.from_bytes(I[:32], "big")
k_recovered = (k_child5 - IL) % N              # k_ลูก = IL + k_แม่  →  k_แม่ = k_ลูก − IL

print("กุญแจส่วนตัวแม่ที่กู้ได้ :", hex(k_recovered)[:20] + "...")
print("ตรงกับของจริงหรือไม่   :", k_recovered == k_parent)

# ถ้าใช้ hardened derivation ข้อมูลที่ HMAC ใช้คือกุญแจส่วนตัวแม่ ผู้โจมตีจึงคำนวณ IL ไม่ได้
k_child5h, _ = ckd_priv(k_parent, c_parent, 0x80000000 + 5)
I_guess = hmac.new(c_parent, K_parent + (0x80000000 + 5).to_bytes(4, "big"), hashlib.sha512).digest()
guess = (k_child5h - int.from_bytes(I_guess[:32], "big")) % N
print("ลองวิธีเดียวกันกับ hardened:", guess == k_parent)
