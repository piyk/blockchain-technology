COIN = 100_000_000                 # 1 BTC = 100,000,000 ซาโตชิ

def block_subsidy(height: int, interval: int = 210_000) -> int:
    """เงินอุดหนุนบล็อก (ซาโตชิ) ตามแนวของ GetBlockSubsidy() ใน Bitcoin Core"""
    halvings = height // interval
    if halvings >= 64:
        return 0
    return (50 * COIN) >> halvings  # เลื่อนบิตไปขวา 1 ครั้ง = หารสองแล้วปัดเศษทิ้ง

def total_supply(interval: int = 210_000) -> int:
    total, height = 0, 0
    while block_subsidy(height, interval) > 0:
        total += block_subsidy(height, interval) * interval   # ทุกบล็อกในช่วงได้เท่ากัน
        height += interval
    return total

if __name__ == "__main__":
    for h in (0, 210_000, 420_000, 630_000, 840_000, 1_050_000):
        print(f"ความสูง {h:>9,}: {block_subsidy(h) / COIN:>10} BTC")
    s = total_supply()
    print(f"อุปทานสูงสุด: {s:,} ซาโตชิ = {s / COIN:,.8f} BTC")
    print("จำนวนครั้งที่เงินอุดหนุนยังไม่เป็นศูนย์:",
          sum(1 for k in range(64) if block_subsidy(k * 210_000) > 0))
