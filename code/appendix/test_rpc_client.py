"""test_rpc_client.py — ทดสอบ rpc_client.py กับเซิร์ฟเวอร์จำลองที่ตอบแบบ Bitcoin Core

ไม่ต้องมี Bitcoin Core: สร้างไดเรกทอรีข้อมูลชั่วคราวที่มี regtest/.cookie แล้วเปิด HTTP server
บนพอร์ตว่างที่ตรวจ Basic auth และตอบ JSON-RPC แบบเดียวกับ bitcoind

    python test_rpc_client.py
"""
import base64
import json
import os
import tempfile
import threading
from decimal import Decimal
from http.server import BaseHTTPRequestHandler, HTTPServer

from rpc_client import BitcoinRPC, RPCError

COOKIE = "__cookie__:5f2c0e1d9a7b3c4d5e6f708192a3b4c5d6e7f8091a2b3c4d5e6f708192a3b4c5"
GENESIS = "0f9188f13cb7b2c71f2a335e3a4fc328bf5beb436012afca590b1a11466e2206"


class FakeNode(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def reply(self, status, obj):
        data = json.dumps(obj).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_POST(self):
        expected = "Basic " + base64.b64encode(COOKIE.encode()).decode()
        if self.headers.get("Authorization") != expected:
            self.send_response(401); self.send_header("Content-Length", "0"); self.end_headers()
            return
        req = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        m, p, rid = req["method"], req["params"], req["id"]
        if m == "getblockchaininfo":
            return self.reply(200, {"result": {"chain": "regtest", "blocks": 0,
                                               "bestblockhash": GENESIS}, "error": None, "id": rid})
        if m == "getblockhash" and p == [0]:
            return self.reply(200, {"result": GENESIS, "error": None, "id": rid})
        if m == "getbalance":
            if self.path != "/wallet/lab4":
                return self.reply(500, {"result": None, "id": rid, "error": {"code": -19,
                    "message": "Wallet file not specified (must request wallet RPC through "
                               "/wallet/<filename> uri-path)."}})
            return self.reply(200, {"result": 50.00000000, "error": None, "id": rid})
        if m == "sendtoaddress":
            return self.reply(200, {"result": {"received": p}, "error": None, "id": rid})
        return self.reply(404, {"result": None, "id": rid,
                                "error": {"code": -32601, "message": "Method not found"}})


def main():
    datadir = tempfile.mkdtemp()
    os.makedirs(os.path.join(datadir, "regtest"))
    with open(os.path.join(datadir, "regtest", ".cookie"), "w") as f:
        f.write(COOKIE)
    server = HTTPServer(("127.0.0.1", 0), FakeNode)
    port = server.server_address[1]
    threading.Thread(target=server.serve_forever, daemon=True).start()

    rpc = BitcoinRPC(datadir=datadir, port=port)
    assert rpc.call("getblockchaininfo")["chain"] == "regtest"
    assert rpc.call("getblockhash", 0) == GENESIS
    try:
        rpc.call("getbalance")
        raise AssertionError("ควรเกิด RPCError -19")
    except RPCError as e:
        assert e.code == -19
    wallet = BitcoinRPC(datadir=datadir, port=port, wallet="lab4")
    assert wallet.call("getbalance") == Decimal("50.0")
    sent = wallet.call("sendtoaddress", address="bcrt1qexample", amount=Decimal("0.1"), fee_rate=10)
    assert sent["received"] == {"address": "bcrt1qexample", "amount": "0.1", "fee_rate": 10}
    try:
        rpc.call("nosuchmethod")
        raise AssertionError("ควรเกิด RPCError -32601")
    except RPCError as e:
        assert e.code == -32601
    bad = BitcoinRPC(datadir=tempfile.mkdtemp(), port=port)
    try:
        bad.call("getblockchaininfo")
        raise AssertionError("ควรแจ้งว่าไม่พบไฟล์ .cookie")
    except RuntimeError as e:
        assert ".cookie" in str(e)
    server.shutdown()
    print("ผ่านการทดสอบทั้ง 6 กรณี")


if __name__ == "__main__":
    main()
