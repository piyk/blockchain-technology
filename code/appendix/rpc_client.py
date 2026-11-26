"""rpc_client.py — เรียก JSON-RPC ของ Bitcoin Core จาก Python ด้วย cookie authentication

ใช้กับภาคผนวก ก ต้องติดตั้งไลบรารี requests ก่อน (pip install requests)

    python rpc_client.py                       # getblockchaininfo บน regtest
    python rpc_client.py getblockhash 0        # เรียกคำสั่งใดก็ได้ พารามิเตอร์เป็น JSON หรือข้อความ
    python rpc_client.py --wallet lab4 getbalance

หมายเหตุ: ทดสอบกับเซิร์ฟเวอร์จำลอง (test_rpc_client.py) แล้ว แต่ยังไม่ได้รันกับโหนด Bitcoin Core จริง
"""
import json
import os
import platform
import sys
from decimal import Decimal

import requests

RPC_PORTS = {"main": 8332, "testnet4": 48332, "signet": 38332, "regtest": 18443}
SUBDIRS = {"main": "", "testnet4": "testnet4", "signet": "signet", "regtest": "regtest"}


class RPCError(Exception):
    def __init__(self, code, message):
        super().__init__(f"RPC error {code}: {message}")
        self.code, self.message = code, message


def default_datadir():
    """ตำแหน่งเริ่มต้นของไดเรกทอรีข้อมูล ตามระบบปฏิบัติการ"""
    system = platform.system()
    if system == "Windows":
        new = os.path.join(os.environ.get("LOCALAPPDATA", ""), "Bitcoin")   # รุ่น 28 ขึ้นไป
        old = os.path.join(os.environ.get("APPDATA", ""), "Bitcoin")        # รุ่นก่อน 28
        if not os.path.isdir(new) and os.path.isdir(old):
            return old
        return new
    if system == "Darwin":
        return os.path.expanduser("~/Library/Application Support/Bitcoin")
    return os.path.expanduser("~/.bitcoin")


class BitcoinRPC:
    def __init__(self, chain="regtest", datadir=None, host="127.0.0.1", port=None,
                 wallet=None, timeout=30):
        self.datadir = datadir or default_datadir()
        self.cookie_path = os.path.join(self.datadir, SUBDIRS[chain], ".cookie")
        self.url = f"http://{host}:{port or RPC_PORTS[chain]}/"
        if wallet is not None:
            self.url += f"wallet/{requests.utils.quote(wallet, safe='')}"
        self.timeout = timeout
        self._id = 0

    def _auth(self):
        # ไฟล์ .cookie ถูกสร้างใหม่ทุกครั้งที่ bitcoind เริ่มทำงาน จึงอ่านใหม่ทุกครั้งที่เรียก
        try:
            with open(self.cookie_path, encoding="utf-8") as f:
                user, _, password = f.read().strip().partition(":")
        except FileNotFoundError:
            raise RuntimeError(f"ไม่พบไฟล์ {self.cookie_path} — bitcoind เปิดอยู่หรือไม่ "
                               "และใช้เครือข่ายและไดเรกทอรีข้อมูลตรงกันหรือไม่") from None
        return user, password

    def call(self, method, *params, **named):
        """เรียกคำสั่ง RPC ส่งพารามิเตอร์ตามตำแหน่ง หรือแบบระบุชื่อ (เลือกอย่างใดอย่างหนึ่ง)"""
        if params and named:
            raise ValueError("ใช้พารามิเตอร์ตามตำแหน่งหรือแบบระบุชื่ออย่างใดอย่างหนึ่ง")
        self._id += 1
        payload = {"jsonrpc": "1.0", "id": self._id, "method": method,
                   "params": named if named else list(params)}
        # Decimal ส่งเป็นข้อความ (Bitcoin Core รับจำนวนเงินเป็นข้อความได้) เพื่อไม่ให้ปัดเศษผิด
        body = json.dumps(payload, default=lambda o: str(o) if isinstance(o, Decimal) else o)
        try:
            r = requests.post(self.url, data=body, auth=self._auth(), timeout=self.timeout,
                              headers={"Content-Type": "application/json"})
        except requests.ConnectionError:
            raise RuntimeError(f"ต่อ {self.url} ไม่ได้ — bitcoind เปิดอยู่หรือไม่ "
                               "และพอร์ต RPC ถูกต้องหรือไม่") from None
        if r.status_code == 401:
            raise RuntimeError("รหัสผ่านไม่ถูกต้อง (HTTP 401) — cookie อาจเป็นของโหนดอื่นหรือของรอบก่อน")
        try:
            # Bitcoin Core ตอบข้อผิดพลาดพร้อม HTTP 404/500 แต่เนื้อหายังเป็น JSON
            reply = json.loads(r.text, parse_float=Decimal)
        except ValueError:
            r.raise_for_status()
            raise
        if reply.get("error"):
            raise RPCError(reply["error"]["code"], reply["error"]["message"])
        return reply["result"]


def parse_arg(text):
    """แปลงอาร์กิวเมนต์จากบรรทัดคำสั่ง: ถ้าเป็น JSON ใช้ค่า JSON ไม่เช่นนั้นใช้เป็นข้อความ"""
    try:
        return json.loads(text, parse_float=Decimal)
    except ValueError:
        return text


def main(argv):
    wallet = None
    if len(argv) >= 2 and argv[0] == "--wallet":
        wallet, argv = argv[1], argv[2:]
    method, args = (argv[0], [parse_arg(a) for a in argv[1:]]) if argv else ("getblockchaininfo", [])
    rpc = BitcoinRPC(chain="regtest", wallet=wallet)
    try:
        result = rpc.call(method, *args)
    except (RPCError, RuntimeError) as e:
        print(e, file=sys.stderr)
        return 1
    print(json.dumps(result, indent=2, ensure_ascii=False, default=str))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
