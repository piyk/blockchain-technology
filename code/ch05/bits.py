import sys

def bits_to_target(bits: int) -> int:
    """แปลงค่า bits (รูปย่อ 4 ไบต์) เป็นค่าเป้าหมาย 256 บิต"""
    exponent = bits >> 24             # ไบต์แรก: จำนวนไบต์ของค่าเป้าหมาย
    coefficient = bits & 0x007FFFFF   # 3 ไบต์ที่เหลือ (บิตบนสุดสงวนไว้เป็นบิตเครื่องหมาย)
    return coefficient * 2 ** (8 * (exponent - 3))

MAX_TARGET = bits_to_target(0x1D00FFFF)   # ค่าเป้าหมายที่นิยามให้ difficulty = 1

def difficulty(bits: int) -> float:
    return MAX_TARGET / bits_to_target(bits)

if __name__ == "__main__":
    bits = int(sys.argv[1], 16) if len(sys.argv) > 1 else 0x1D00FFFF
    target = bits_to_target(bits)
    print(f"bits       : 0x{bits:08x}")
    print(f"exponent   : 0x{bits >> 24:02x} = {bits >> 24}")
    print(f"coefficient: 0x{bits & 0x7FFFFF:06x}")
    print(f"target     : {target:064x}")
    print(f"ศูนย์นำหน้า : {64 - len(f'{target:x}')} หลักฐานสิบหก")
    print(f"difficulty : {difficulty(bits)}")
