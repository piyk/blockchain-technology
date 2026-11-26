EXPECTED = 2016 * 10                     # เวลาที่คาดหมายของ 2,016 บล็อก = 20,160 นาที

def new_difficulty(old: float, actual_minutes: float) -> float:
    """คำนวณ difficulty ใหม่ โดยจำกัดการเปลี่ยนแปลงไม่เกิน 4 เท่าต่อรอบ"""
    clamped = min(max(actual_minutes, EXPECTED / 4), EXPECTED * 4)
    return old * EXPECTED / clamped

if __name__ == "__main__":
    cases = [(1, 15_000), (917, 12_000), (100, 4_000), (100, 100_000)]
    for old, minutes in cases:
        print(f"difficulty {old:>4} ใช้เวลา {minutes:>7,} นาที → {new_difficulty(old, minutes):.4f}")
    # ตัวอย่างจากเวลาของบล็อกจริง (timestamp เป็นวินาที)
    minutes = (1279008237 - 1278381464) / 60
    print(f"ช่วงเวลา {minutes:,.2f} นาที → {new_difficulty(23, minutes):.4f}")
