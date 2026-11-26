import hashlib

# ข้อมูลขนาดต่างกันมาก แต่ค่าแฮชยาวเท่ากันเสมอ
inputs = [b"", b"a", b"IT25309", b"x" * 1_000_000]
for data in inputs:
    digest = hashlib.sha256(data).hexdigest()
    label = repr(data) if len(data) < 20 else f"<ข้อมูล {len(data):,} ไบต์>"
    print(f"{label:22} {digest[:16]}…  ({len(digest) // 2} ไบต์)")

# เชิงกำหนด: แฮชข้อมูลเดิมกี่ครั้งก็ได้ค่าเดิม
print(hashlib.sha256(b"IT25309").hexdigest() == hashlib.sha256(b"IT25309").hexdigest())
