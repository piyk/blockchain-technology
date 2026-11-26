"""test_vectors.py — ตรวจโค้ดสอนของบทที่ 7 กับค่าทดสอบที่เผยแพร่ (รันก่อนใช้ในปฏิบัติการ)

    python test_vectors.py
"""
from ec_teach import G, n, point_mul, pubkey_bytes, pubkey_from_bytes, on_curve
from address_teach import hash160, base58check, segwit_address, bech32_polymod, hrp_expand, CHARSET
from schnorr_teach import schnorr_sign, schnorr_verify, taproot_output_key, xbytes
from ripemd160_teach import ripemd160

ok = 0


def check(name, got, want):
    global ok
    assert got == want, f"{name}: ได้ {got} แต่ควรได้ {want}"
    ok += 1
    print("ผ่าน", name)


# 1) เส้นโค้งและกุญแจสาธารณะ
check("1xG = G", point_mul(1), G)
check("nxG = จุดที่อนันต์", point_mul(n), None)
check("(n-1)xG บนเส้นโค้ง", on_curve(point_mul(n - 1)), True)
K1 = pubkey_bytes(point_mul(1))
check("pubkey ของ k=1", K1.hex(), "0279be667ef9dcbbac55a06295ce870b07029bfcdb2dce28d959f2815b16f81798")
check("คลายการบีบอัด", pubkey_from_bytes(K1), G)
kmb = 0x1E99423A4ED27608A15A2616A2B0E9E52CED330AC530EDCC32C8FFC6A526AEDD   # Mastering Bitcoin บทที่ 4
check("pubkey บีบอัด (MB)", pubkey_bytes(point_mul(kmb)).hex(),
      "03f028892bad7ed57d2fb57bf33081d5cfcf6f9ed3d3d7f159c2e2fff579dc341a")

# 2) HASH160, Base58Check, WIF
check("RIPEMD-160('abc')", ripemd160(b"abc").hex(), "8eb208f7e05d987a9b044a8e98c6b087f15a0bfc")
check("HASH160 ของ k=1", hash160(K1).hex(), "751e76e8199196d454941c45d1b3a323f1433bd6")
check("P2PKH ของ k=1", base58check(b"\x00", hash160(K1)), "1BgGZ9tcN4rm9KBzDn7KprQz87SZ26SAMH")
check("P2PKH ไม่บีบอัด k=1", base58check(b"\x00", hash160(pubkey_bytes(G, False))),
      "1EHNa6Q4Jz2uvNExL497mE43ikXhwF6kZm")
check("WIF (MB)", base58check(b"\x80", kmb.to_bytes(32, "big")),
      "5J3mBbAH58CpQ3Y5RNJpUKPE62SQ5tfcvU2JpbnkeyhfsYB1Jcn")
check("WIF-compressed (MB)", base58check(b"\x80", kmb.to_bytes(32, "big") + b"\x01"),
      "KxFC1jmwwCoACiCAWZ3eXa96mBM6tb3TYzGmf6YwgdGWZgawvrtJ")

# 3) Bech32 (BIP173) และ Bech32m (BIP350)
for s, const in [("a12uel5l", 1), ("abcdef1qpzry9x8gf2tvdw0s3jn54khce6mua7lmqqqxw", 1),
                 ("a1lqfn3a", 0x2BC830A3), ("abcdef1l7aum6echk45nj3s0wdvt2fg8x9yrzpqzd3ryx", 0x2BC830A3)]:
    hrp, data = s.rsplit("1", 1)
    check(f"checksum {s[:12]}…", bech32_polymod(hrp_expand(hrp) + [CHARSET.find(c) for c in data]), const)
check("P2WPKH ของ k=1", segwit_address("bc", 0, hash160(K1)), "bc1qw508d6qejxtdg4y5r3zarvary0c5xw7kv8f3t4")
check("P2WSH (BIP173)", segwit_address("tb", 0, bytes.fromhex(
    "1863143c14c5166804bd19203356da136c985678cd4d27a1b8c6329604903262")),
    "tb1qrp33g0q5c5txsp9arysrx4k6zdkfs4nce4xj0gdcccefvpysxf3q0sl5k7")
check("P2TR (MB บทที่ 4)", segwit_address("bc", 1, bytes.fromhex(
    "2ceefa5fa770ff24f87c5475d76eab519eda6176b11dbe1618fcf755bfac5311")),
    "bc1p9nh05ha8wrljf7ru236awm4t2x0d5ctkkywmu9sclnm4t0av2vgs4k3au7")

# 4) Schnorr (BIP340 ค่าทดสอบที่ 0) และ Taproot (BIP86 แอดเดรสแรก)
sig = schnorr_sign(3, bytes(32), bytes(32))
check("BIP340 vector 0", sig.hex().upper(),
      "E907831F80848D1069A5371B402410364BDF1C5F8307B0084C55F1CE2DCA8215"
      "25F66A4A85EA8B71E482A74F382D2CE5EBEEE8FDB2172F477DF4900D310536C0")
check("BIP340 verify", schnorr_verify(xbytes(point_mul(3)), bytes(32), sig), True)
out = taproot_output_key(bytes.fromhex("cc8a4bc64d897bddc5fbc2f670f7a8ba0b386779106cf1223c6fc5d7cd6fc115"))
check("BIP86 output key", out.hex(), "a60869f0dbcf1dc659c9cecbaf8050135ea9e8cdc487053f1dc6880949dc684c")
check("BIP86 address", segwit_address("bc", 1, out),
      "bc1p5cyxnuxmeuwuvkwfem96lqzszd02n6xdcjrs20cac6yqjjwudpxqkedrcr")

print(f"ผ่านทั้งหมด {ok} รายการ")
