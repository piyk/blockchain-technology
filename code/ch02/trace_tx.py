"""(ไม่บังคับ) ตามรอยธุรกรรมบน signet ย้อนกลับไปตามอินพุตแรก ผ่าน API สาธารณะของ mempool.space

    python trace_tx.py <txid> [จำนวนขั้นที่ย้อน]

ต้องเชื่อมต่ออินเทอร์เน็ต ใช้เฉพาะไลบรารีมาตรฐานของ Python
ข้อควรระวัง: ผู้ให้บริการ block explorer เห็นว่าผู้อ่านค้นหาธุรกรรมใด อย่าใช้กับธุรกรรมที่มีมูลค่าจริงของตนเอง
"""
import json
import sys
import urllib.request

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

API = "https://mempool.space/signet/api"


def get(path):
    req = urllib.request.Request(API + path, headers={"User-Agent": "textbook-lab"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.load(r)


def show(txid):
    tx = get(f"/tx/{txid}")
    st = tx["status"]
    where = f"บล็อก {st['block_height']}" if st["confirmed"] else "ยังอยู่ในเมมพูล"
    print(f"txid {txid[:16]}…  ({where})")
    for i, vin in enumerate(tx["vin"]):
        if vin.get("is_coinbase"):
            print(f"  อินพุต {i}: คอยน์เบส (สร้างเหรียญใหม่)")
        else:
            print(f"  อินพุต {i}: {vin['txid'][:16]}…:{vin['vout']}  {vin['prevout']['value']:,} sat")
    for n, out in enumerate(tx["vout"][:4]):
        print(f"  เอาต์พุต {n}: {out['value']:,} sat  ({out['scriptpubkey_type']})")
    if len(tx["vout"]) > 4:
        print(f"  … และเอาต์พุตอื่นอีก {len(tx['vout']) - 4} รายการ")
    print(f"  ค่าธรรมเนียม {tx['fee']:,} sat")
    return tx


txid = sys.argv[1]
steps = int(sys.argv[2]) if len(sys.argv) > 2 else 2
for _ in range(steps + 1):
    tx = show(txid)
    first = tx["vin"][0]
    if first.get("is_coinbase"):
        break
    txid = first["txid"]               # ย้อนไปยังธุรกรรมที่สร้างเอาต์พุตที่อินพุตแรกนำมาใช้
