"""lab_addr.py — สร้างแอดเดรสจากกุญแจสาธารณะเพื่อเทียบกับ bitcoin-cli (ปฏิบัติการที่ 7)

ใช้งาน:
    python lab_addr.py <กุญแจสาธารณะ 33 ไบต์ฐานสิบหก>        แอดเดรส 3 แบบจากกุญแจเดียว
    python lab_addr.py --taproot <internal key 32 ไบต์>      แอดเดรส P2TR (bech32m)
    เพิ่ม --mainnet เพื่อแสดงแอดเดรสของเครือข่ายจริง (ค่าเริ่มต้นคือ regtest)

ใช้กับกุญแจสาธารณะเท่านั้น โปรแกรมไม่ต้องการและห้ามป้อนกุญแจส่วนตัว
"""
import sys
from address_teach import hash160, base58check, segwit_address
from schnorr_teach import taproot_output_key

NET = {  # (P2PKH version, P2SH version, bech32 HRP)
    "regtest": (b"\x6f", b"\xc4", "bcrt"),
    "mainnet": (b"\x00", b"\x05", "bc"),
}


def main(argv):
    net = "mainnet" if "--mainnet" in argv else "regtest"
    args = [a for a in argv if not a.startswith("--")]
    v_pkh, v_sh, hrp = NET[net]
    if "--taproot" in argv:
        internal = bytes.fromhex(args[0])
        out = taproot_output_key(internal)
        print("internal key   :", internal.hex())
        print("output key     :", out.hex())
        print("scriptPubKey   :", "5120" + out.hex())
        print("P2TR (bech32m) :", segwit_address(hrp, 1, out))
        return
    K = bytes.fromhex(args[0])
    if len(K) != 33 or K[0] not in (2, 3):
        sys.exit("ต้องเป็นกุญแจสาธารณะแบบบีบอัด 33 ไบต์ (66 ตัวอักษร ขึ้นต้นด้วย 02 หรือ 03)")
    h = hash160(K)
    redeem = b"\x00\x14" + h                      # สคริปต์ P2WPKH ที่ถูกห่อใน P2SH
    print("เครือข่าย             :", net)
    print("HASH160(pubkey)      :", h.hex())
    print("legacy (P2PKH)       :", base58check(v_pkh, h))
    print("  scriptPubKey       :", "76a914" + h.hex() + "88ac")
    print("p2sh-segwit (P2SH)   :", base58check(v_sh, hash160(redeem)))
    print("  scriptPubKey       :", "a914" + hash160(redeem).hex() + "87")
    print("bech32 (P2WPKH)      :", segwit_address(hrp, 0, h))
    print("  scriptPubKey       :", "0014" + h.hex())


if __name__ == "__main__":
    main(sys.argv[1:])
