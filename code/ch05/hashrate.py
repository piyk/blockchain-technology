def expected_hashes(difficulty: float) -> float:
    """จำนวนแฮชที่คาดว่าต้องลองก่อนพบบล็อก ≈ difficulty × 2^32"""
    return difficulty * 2**32

D = 86_388_558_925_171.02               # difficulty ของบล็อกความสูง 840,000 (เมษายน 2024)
network = expected_hashes(D) / 600      # เครือข่ายพบ 1 บล็อกทุก 600 วินาทีโดยเฉลี่ย
print(f"แฮชที่คาดหมายต่อบล็อก : {expected_hashes(D):.3e}")
print(f"แฮชเรตของเครือข่าย   : {network / 1e18:,.0f} EH/s")
miner = 200e12                          # เครื่อง ASIC 1 เครื่อง 200 TH/s
seconds = expected_hashes(D) / miner
print(f"เวลาที่คาดหมายของเครื่อง 200 TH/s: {seconds / 86400 / 365.25:,.1f} ปี")
print(f"สัดส่วนแฮชเรตของเครื่องนี้       : {miner / network:.2e}")
