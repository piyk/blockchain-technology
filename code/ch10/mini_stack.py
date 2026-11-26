# เครื่องสแต็กขนาดเล็กสำหรับสคริปต์ที่มีแต่ตัวเลข (ไม่มีลายมือชื่อ)
def run(script):
    stack = []
    print(f"สคริปต์: {script}")
    for step, token in enumerate(script.split(), start=1):
        if token == "OP_ADD":              # ดึง 2 ค่าออก บวกกัน ใส่ผลกลับ
            b, a = stack.pop(), stack.pop()
            stack.append(a + b)
        elif token == "OP_SUB":            # a - b โดย b คือค่าบนสุด
            b, a = stack.pop(), stack.pop()
            stack.append(a - b)
        elif token == "OP_EQUAL":          # เท่ากันได้ 1 (TRUE) ไม่เท่าได้ 0 (FALSE)
            b, a = stack.pop(), stack.pop()
            stack.append(1 if a == b else 0)
        elif token == "OP_DUP":            # ทำสำเนาค่าบนสุด
            stack.append(stack[-1])
        else:                              # ข้อมูล: ผลักลงสแต็ก
            stack.append(int(token))
        print(f"  ขั้น {step}: {token:<9} สแต็ก (ล่าง->บน) = {stack}")
    ok = bool(stack) and stack[-1] != 0
    print("  ผล:", "ถูกต้อง (TRUE)" if ok else "ไม่ถูกต้อง (FALSE)")
    return ok

if __name__ == "__main__":
    run("2 3 OP_ADD 5 OP_EQUAL")
    run("2 7 OP_ADD 3 OP_SUB 1 OP_ADD 7 OP_EQUAL")
