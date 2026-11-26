"""แปลงผลของ listdescriptors (แบบสาธารณะ) ให้เป็นอาร์กิวเมนต์ของ importdescriptors

ใช้ในปฏิบัติการที่ 8 งานที่ 5:
    bitcoin-cli -regtest -rpcwallet=lab8 listdescriptors > desc.json
    python make_import.py desc.json wpkh > import.txt
แล้วส่งไฟล์ import.txt ให้ bitcoin-cli ผ่าน -stdin (ดูใบงาน)
"""
import json
import sys

data = json.load(open(sys.argv[1], encoding="utf-8-sig"))
kind = sys.argv[2] if len(sys.argv) > 2 else "wpkh"
requests = []
for d in data["descriptors"]:
    if not d["desc"].startswith(kind + "("):
        continue
    if "prv" in d["desc"]:
        sys.exit("พบกุญแจส่วนตัวในไฟล์ ให้ใช้ listdescriptors โดยไม่ใส่ true")
    requests.append({"desc": d["desc"], "timestamp": 0, "active": True,
                     "internal": d.get("internal", False), "range": d.get("range", [0, 999])})
print(json.dumps(requests, separators=(",", ":")))
