"""chainwork.py — งานของบล็อก (block work) และงานสะสม (chainwork) จากค่า bits

Bitcoin Core คำนวณงานของบล็อกหนึ่งบล็อกเป็น 2^256 / (target + 1)
คือจำนวนแฮชที่ต้องลองโดยเฉลี่ยจนกว่าจะเจอแฮชที่ไม่เกิน target
"""


def bits_to_target(bits: int) -> int:
    exponent, coefficient = bits >> 24, bits & 0xFFFFFF
    return coefficient * 2 ** (8 * (exponent - 3))


def block_work(bits: int) -> int:
    return 2 ** 256 // (bits_to_target(bits) + 1)


if __name__ == "__main__":
    for name, bits in [("regtest", 0x207FFFFF), ("mainnet ปี 2009", 0x1D00FFFF)]:
        w = block_work(bits)
        print(f"{name:16s} bits={bits:08x}  งานต่อบล็อก={w:,} (0x{w:x})")

    # สายโซ่ 2 สายที่แยกจากบล็อกแม่เดียวกัน: นับจำนวนบล็อกอย่างเดียวจะตัดสินผิด
    easy, hard = 0x1D00FFFF, 0x1C7FFF80          # hard ยากกว่า easy ประมาณ 2 เท่า
    chain_a = [easy, easy, easy]                 # 3 บล็อก ความยากต่ำ
    chain_b = [hard, hard]                       # 2 บล็อก ความยากสูง
    for name, chain in [("A", chain_a), ("B", chain_b)]:
        total = sum(block_work(b) for b in chain)
        print(f"สายโซ่ {name}: {len(chain)} บล็อก งานสะสมส่วนที่แยก = {total:,}")
