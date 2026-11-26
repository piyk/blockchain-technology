"""decide.py — กรอบการตัดสินใจ "ควรใช้บล็อกเชนหรือไม่" ของ Wüst & Gervais (2018)

ใช้กับบทที่ 14 และโครงงานกลุ่ม: ตอบคำถาม 6 ข้อด้วย True/False แล้วโปรแกรมจะพิมพ์
เส้นทางการตัดสินใจทีละขั้น พร้อมผลลัพธ์สุดท้าย
"""


def decide(store_state, multiple_writers, online_ttp, writers_known,
           writers_trusted, public_verifiability):
    """คืนค่า (ผลลัพธ์, รายการขั้นที่ผ่าน) ตามลำดับคำถามในผังการตัดสินใจ"""
    trail = []

    def ask(question, answer):
        trail.append(f"{question} → {'ใช่' if answer else 'ไม่'}")
        return answer

    if not ask("1. ต้องเก็บสถานะ (ข้อมูล) หรือไม่", store_state):
        return "ไม่ต้องใช้บล็อกเชน (ไม่ต้องมีฐานข้อมูล)", trail
    if not ask("2. มีผู้เขียนข้อมูลหลายรายหรือไม่", multiple_writers):
        return "ไม่ต้องใช้บล็อกเชน (ใช้ฐานข้อมูลปกติ)", trail
    if ask("3. มีบุคคลที่สามที่ทุกฝ่ายไว้ใจให้ดูแลหรือไม่", online_ttp):
        return "ไม่ต้องใช้บล็อกเชน (ให้บุคคลที่สามดูแล)", trail
    if not ask("4. รู้จักผู้เขียนทุกรายหรือไม่", writers_known):
        return "บล็อกเชนแบบไม่ต้องขออนุญาต (Permissionless)", trail
    if ask("5. ไว้ใจผู้เขียนทุกรายหรือไม่", writers_trusted):
        return "ไม่ต้องใช้บล็อกเชน (ผู้เขียนไว้ใจกันอยู่แล้ว)", trail
    if ask("6. ต้องให้สาธารณะตรวจสอบได้หรือไม่", public_verifiability):
        return "บล็อกเชนแบบมีการอนุญาตที่สาธารณะอ่านได้", trail
    return "บล็อกเชนแบบมีการอนุญาตเฉพาะกลุ่ม", trail


def report(name, **answers):
    result, trail = decide(**answers)
    print(f"โจทย์: {name}")
    for line in trail:
        print("  " + line)
    print(f"  ผลลัพธ์: {result}\n")


if __name__ == "__main__":
    # ตัวอย่างที่ 1 หนังสือค้ำประกันอิเล็กทรอนิกส์ระหว่างธนาคาร (ทำเต็มในบทที่ 14)
    report("หนังสือค้ำประกันอิเล็กทรอนิกส์ระหว่างธนาคาร",
           store_state=True, multiple_writers=True, online_ttp=False,
           writers_known=True, writers_trusted=False, public_verifiability=False)
    # ตัวอย่างที่ 2 ใบปริญญาดิจิทัลของมหาวิทยาลัยแห่งเดียว
    report("ใบปริญญาดิจิทัลของมหาวิทยาลัยแห่งเดียว",
           store_state=True, multiple_writers=False, online_ttp=True,
           writers_known=True, writers_trusted=True, public_verifiability=True)
