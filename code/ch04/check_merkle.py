import json
import sys
from merkle import merkle_root   # ใช้ฟังก์ชันจากโปรแกรมก่อนหน้า

# อ่านผลของ: bitcoin-cli -regtest getblock <แฮชบล็อก> 1 > block.json
block = json.load(open(sys.argv[1], encoding="utf-8-sig"))
computed = merkle_root(block["tx"])
print("จำนวนธุรกรรม     :", len(block["tx"]))
print("merkleroot ในบล็อก:", block["merkleroot"])
print("คำนวณได้          :", computed)
print("ตรงกัน" if computed == block["merkleroot"] else "ไม่ตรงกัน")
