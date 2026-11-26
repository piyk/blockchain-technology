"""บัญชีแยกประเภทจำลองที่ผูกรายการด้วยแฮช เพื่อดูว่าการแก้ไขย้อนหลังถูกตรวจพบอย่างไร"""
import hashlib
import json
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")


def record_hash(rec):
    """แฮช SHA-256 ของรายการ (แปลงเป็น JSON ที่เรียงคีย์แล้ว เพื่อให้ได้ไบต์เดิมทุกครั้ง)"""
    data = json.dumps(rec, sort_keys=True, ensure_ascii=False).encode("utf-8")
    return hashlib.sha256(data).hexdigest()


def build(entries):
    ledger, prev = [], "0" * 64
    for sender, receiver, sat in entries:
        rec = {"prev": prev, "from": sender, "to": receiver, "sat": sat}
        ledger.append(rec)
        prev = record_hash(rec)
    return ledger, prev                 # prev ตัวสุดท้ายคือแฮชล่าสุด (ทุกคนจดค่านี้ไว้)


def verify(ledger, tip):
    prev = "0" * 64
    for i, rec in enumerate(ledger):
        if rec["prev"] != prev:
            return f"ผิดที่รายการ {i}: prev ไม่ตรงกับแฮชของรายการ {i - 1}"
        prev = record_hash(rec)
    return "ถูกต้อง" if prev == tip else "ผิด: แฮชล่าสุดไม่ตรงกับที่จดไว้"


ledger, tip = build([("แคโรล", "อลิซ", 50000), ("อลิซ", "บ็อบ", 2000), ("บ็อบ", "แคโรล", 1500)])
for i, rec in enumerate(ledger):
    print(i, rec["from"], "->", rec["to"], rec["sat"], "prev =", rec["prev"][:12] + "…")
print("แฮชล่าสุด :", tip[:12] + "…")
print("ตรวจครั้งที่ 1:", verify(ledger, tip))

ledger[1]["sat"] = 20000                # แอบแก้จำนวนเงินในรายการที่ 1
print("ตรวจครั้งที่ 2:", verify(ledger, tip))
