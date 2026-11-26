import json
import sys
from decimal import Decimal
from subsidy import block_subsidy, COIN

# อ่านผลของ: bitcoin-cli -regtest getblock <แฮชบล็อก> 2 > block2.json
block = json.load(open(sys.argv[1], encoding="utf-8-sig"), parse_float=Decimal)
interval = int(sys.argv[2]) if len(sys.argv) > 2 else 150   # regtest ลดรางวัลทุก 150 บล็อก
coinbase = block["tx"][0]
paid = sum(out["value"] for out in coinbase["vout"])
fees = sum(tx.get("fee", Decimal(0)) for tx in block["tx"][1:])
subsidy = Decimal(block_subsidy(block["height"], interval)) / COIN
print("ความสูงบล็อก          :", block["height"])
print("ข้อมูลคอยน์เบส (hex)   :", coinbase["vin"][0]["coinbase"])
print("จำนวนเอาต์พุตคอยน์เบส :", len(coinbase["vout"]))
print("คอยน์เบสจ่ายรวม (BTC) :", paid)
print("เงินอุดหนุนตามสูตร    :", subsidy)
print("ค่าธรรมเนียมรวม       :", fees)
print("ถูกต้อง" if paid <= subsidy + fees else "จ่ายเกินกว่าที่กฎอนุญาต")
