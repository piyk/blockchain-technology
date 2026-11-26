"""แลกเปลี่ยนโทเค็นในพูลแบบ constant product (x · y = k) พร้อมค่าธรรมเนียม 0.3%
(code/ch13/amm_swap.py)  สูตรเดียวกับ Uniswap v2
"""
FEE = 0.003                                   # ค่าธรรมเนียม 0.3% ตกเป็นของผู้ให้สภาพคล่อง

def swap(x, y, dx, fee=FEE):
    """ใส่โทเค็น X จำนวน dx เข้าพูลที่มีสำรอง (x, y) คืนจำนวน Y ที่ได้และสำรองใหม่"""
    dx_eff = dx * (1 - fee)                   # ส่วนที่นำไปคำนวณราคาหลังหักค่าธรรมเนียม
    dy = y * dx_eff / (x + dx_eff)            # จาก (x + dx_eff)(y - dy) = x · y
    return dy, x + dx, y - dy                 # ค่าธรรมเนียมยังอยู่ในพูล

x, y = 100.0, 300_000.0                       # พูล ETH/USDC: 100 ETH กับ 300,000 USDC
print(f"ก่อนแลก : x = {x:,.2f} ETH, y = {y:,.2f} USDC, k = {x * y:,.2f}")
print(f"ราคาตลาดก่อนแลก = y/x = {y / x:,.2f} USDC ต่อ ETH")

dy, x2, y2 = swap(x, y, 10)
print(f"อลิซใส่ 10 ETH ได้รับ {dy:,.2f} USDC (ราคาเฉลี่ย {dy / 10:,.2f} USDC ต่อ ETH)")
print(f"หลังแลก : x = {x2:,.2f} ETH, y = {y2:,.2f} USDC, k = {x2 * y2:,.2f}")
print(f"ราคาตลาดหลังแลก = {y2 / x2:,.2f} USDC ต่อ ETH")

print("\nขนาดคำสั่ง  ได้รับ (USDC)  ราคาเฉลี่ย  ต่ำกว่าราคาตลาด")
for dx in (0.1, 1, 10, 50):
    out, _, _ = swap(x, y, dx)
    avg = out / dx
    print(f"{dx:>6} ETH  {out:>13,.2f}  {avg:>10,.2f}  {1 - avg / (y / x):>8.2%}")
