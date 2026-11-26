"""คำนวณค่าธรรมเนียมธุรกรรม Ethereum ตาม EIP-1559 (code/ch13/eip1559_fee.py)"""
GWEI = 10**9                                   # 1 gwei = 10^9 wei
ETH = 10**18                                   # 1 ETH  = 10^18 wei

def fee(gas_used, base_fee, max_priority, max_fee):
    """คืน (ราคาต่อ gas ที่จ่ายจริง, ส่วนที่ถูกเผา, ส่วนที่ผู้ตรวจสอบได้) หน่วย wei"""
    assert max_fee >= base_fee, "maxFeePerGas ต่ำกว่า base fee ธุรกรรมยังเข้าบล็อกไม่ได้"
    tip = min(max_priority, max_fee - base_fee)     # priority fee ที่จ่ายได้จริง
    price = base_fee + tip
    return price, gas_used * base_fee, gas_used * tip

def next_base_fee(base_fee, gas_used, gas_target):
    """base fee ของบล็อกถัดไป ปรับได้ไม่เกิน 1/8 (12.5%) ต่อบล็อก"""
    if gas_used > gas_target:
        return base_fee + max(base_fee * (gas_used - gas_target) // gas_target // 8, 1)
    return base_fee - base_fee * (gas_target - gas_used) // gas_target // 8

# โอน ETH ธรรมดาใช้ 21,000 gas
price, burned, tip = fee(21_000, base_fee=20 * GWEI, max_priority=2 * GWEI, max_fee=30 * GWEI)
print(f"ราคาที่จ่ายจริง   {price / GWEI} gwei ต่อ gas")
print(f"ค่าธรรมเนียมรวม   {(burned + tip) / ETH:.6f} ETH")
print(f"  ถูกเผา (base)   {burned / ETH:.6f} ETH")
print(f"  ให้ผู้ตรวจสอบ   {tip / ETH:.6f} ETH")
print(f"  ไม่ถูกเก็บ      {(21_000 * 30 * GWEI - burned - tip) / ETH:.6f} ETH (ส่วนต่างจากเพดาน maxFee)")

target = 18_000_000                            # สมมุติ gas limit 36 ล้าน เป้าหมายครึ่งหนึ่ง
b = 20 * GWEI
for used in (36_000_000, 36_000_000, 18_000_000, 0):
    b = next_base_fee(b, used, target)
    print(f"บล็อกใช้ {used:>10,} gas → base fee บล็อกถัดไป {b / GWEI:.4f} gwei")
