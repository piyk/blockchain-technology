"""proof_of_existence.py — พิสูจน์การมีอยู่ของเอกสารด้วยค่าแฮช (บทที่ 14)

เก็บเฉพาะค่าแฮช 32 ไบต์ของเอกสารไว้บนสายโซ่ ตัวเอกสารเก็บนอกสายโซ่
ผู้ตรวจที่ได้รับเอกสารมาคำนวณแฮชซ้ำแล้วเทียบกับค่าที่บันทึกไว้
"""
import hashlib


def digest(document: bytes) -> str:
    """ค่าแฮช SHA-256 ของเอกสาร เป็นฐานสิบหก 64 ตัวอักษร"""
    return hashlib.sha256(document).hexdigest()


def op_return_script(digest_hex: str) -> str:
    """scriptPubKey แบบ OP_RETURN (0x6a) ตามด้วยคำสั่งผลักข้อมูล 32 ไบต์ (0x20)"""
    payload = bytes.fromhex(digest_hex)
    assert len(payload) <= 75, "ข้อมูลยาวเกินกว่าจะผลักด้วยไบต์ความยาวไบต์เดียว"
    return "6a" + f"{len(payload):02x}" + payload.hex()


def verify(document: bytes, recorded_digest: str) -> bool:
    return digest(document) == recorded_digest


if __name__ == "__main__":
    original = ("มหาวิทยาลัยตัวอย่าง ขอรับรองว่า แคโรล ใจดี "
                "สำเร็จการศึกษาหลักสูตรวิทยาศาสตรบัณฑิต "
                "เกียรตินิยมอันดับ 2 เลขที่ 2569/00123").encode("utf-8")
    recorded = digest(original)
    print("ขนาดเอกสาร      :", len(original), "ไบต์")
    print("แฮชที่บันทึก     :", recorded)
    print("OP_RETURN script:", op_return_script(recorded))

    forged = original.replace("อันดับ 2".encode(), "อันดับ 1".encode())
    print("ตรวจฉบับจริง     :", verify(original, recorded))
    print("ตรวจฉบับแก้ไข    :", verify(forged, recorded))
    print("แฮชฉบับแก้ไข     :", digest(forged))
