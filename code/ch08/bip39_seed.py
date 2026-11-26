import hashlib
import unicodedata

# 4 คำแรกของรายการคำภาษาอังกฤษ 2,048 คำใน BIP39 (รายการเต็มอยู่ในคลัง bitcoin/bips)
WORDLIST_HEAD = ["abandon", "ability", "able", "about"]

def entropy_to_indices(entropy: bytes):
    """ขั้นที่ 1–4: เติม checksum แล้วตัดเป็นกลุ่มละ 11 บิต"""
    ent_bits = len(entropy) * 8                  # 128 บิต → 12 คำ, 256 บิต → 24 คำ
    cs_bits = ent_bits // 32                     # ความยาว checksum = ENT / 32
    checksum = hashlib.sha256(entropy).digest()[0] >> (8 - cs_bits)
    bits = (int.from_bytes(entropy, "big") << cs_bits) | checksum
    total = ent_bits + cs_bits
    return [(bits >> (total - 11 * (i + 1))) & 0x7FF for i in range(total // 11)], checksum

def mnemonic_to_seed(mnemonic: str, passphrase: str = "") -> bytes:
    """ขั้นที่ 5: PBKDF2-HMAC-SHA512 วน 2,048 รอบ ได้ซีด 512 บิต"""
    m = unicodedata.normalize("NFKD", mnemonic).encode()
    salt = unicodedata.normalize("NFKD", "mnemonic" + passphrase).encode()
    return hashlib.pbkdf2_hmac("sha512", m, salt, 2048)

if __name__ == "__main__":
    # เวกเตอร์ทดสอบชุดแรกของ BIP39
    entropy = bytes(16)                              # 00 00 ... 00 (128 บิต)
    indices, cs = entropy_to_indices(entropy)
    print("checksum (4 บิต)  :", format(cs, "04b"))
    print("ดัชนีคำ           :", indices)
    words = " ".join(WORDLIST_HEAD[i] for i in indices)
    print("รหัสกู้คืน        :", words)

    seed = mnemonic_to_seed(words, "TREZOR")
    print("ซีด (512 บิต)     :", seed.hex()[:64])
    print("                   ", seed.hex()[64:])
    expected = ("c55257c360c07c72029aebc1b53c05ed0362ada38ead3e3e9efa3708e5349553"
                "1f09a6987599d18264c1e1c92f2cf141630c7a3c4ab7c81b2f001698e7463b04")
    print("ตรงกับเวกเตอร์ทดสอบ:", seed.hex() == expected)
    print("ถ้าไม่ใส่ passphrase:", mnemonic_to_seed(words).hex()[:32] + "...")
