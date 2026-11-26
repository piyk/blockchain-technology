"""จำลองการโจมตีแบบ Reentrancy ด้วย Python (code/ch13/reentrancy_sim.py)

Bank เลียนแบบสัญญาที่เก็บยอดฝากของแต่ละคน และโอนเงินออกด้วยการ "เรียก" ผู้รับ
ซึ่งเปิดโอกาสให้ผู้รับที่เป็นสัญญารันโค้ดของตนเองก่อนที่ withdraw จะทำงานเสร็จ
"""

class Bank:
    def __init__(self, safe):
        self.safe = safe                      # True = ใช้รูปแบบ checks-effects-interactions
        self.balances = {}
        self.ether = 0                        # เงินทั้งหมดที่สัญญาถืออยู่

    def deposit(self, who, amount):
        self.balances[who.name] = self.balances.get(who.name, 0) + amount
        self.ether += amount

    def withdraw(self, who):
        amount = self.balances.get(who.name, 0)
        if amount == 0 or self.ether < amount:            # checks
            return
        if self.safe:
            self.balances[who.name] = 0                     # effects ก่อน
            self.ether -= amount
            who.receive(self, amount)                       # interactions ทีหลัง
        else:
            self.ether -= amount
            who.receive(self, amount)                       # interactions ก่อน (ผิด)
            self.balances[who.name] = 0                     # effects ทีหลัง

class User:
    def __init__(self, name):
        self.name, self.wallet = name, 0
    def receive(self, bank, amount):
        self.wallet += amount

class Attacker(User):
    def receive(self, bank, amount):                        # ทำหน้าที่เหมือน fallback/receive
        self.wallet += amount
        bank.withdraw(self)                                 # เรียก withdraw ซ้ำทันที

for safe in (False, True):
    bank = Bank(safe)
    alice, bob, mallory = User("alice"), User("bob"), Attacker("mallory")
    bank.deposit(alice, 50)
    bank.deposit(bob, 40)
    bank.deposit(mallory, 10)
    bank.withdraw(mallory)
    label = "แบบแก้ไขแล้ว" if safe else "แบบมีช่องโหว่"
    print(f"{label}: mallory ฝาก 10 ได้คืน {mallory.wallet}, "
          f"เงินเหลือในสัญญา {bank.ether} (ควรเหลือ 90)")
