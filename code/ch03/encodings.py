import base64
from base58check import b58encode, sha256d

payload = bytes.fromhex("00" + "62e907b15cbf27d5425399ebf6f0fb50ebb88f18")
data = payload + sha256d(payload)[:4]          # version + HASH160 + checksum = 25 ไบต์
print("ขนาดข้อมูล:", len(data), "ไบต์")
for name, text in [("Base16", data.hex()),
                   ("Base64", base64.b64encode(data).decode()),
                   ("Base58", b58encode(data))]:
    print(f"{name}: {text}  ({len(text)} อักขระ)")
