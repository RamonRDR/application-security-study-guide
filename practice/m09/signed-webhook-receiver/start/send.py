"""Plays the payment company, only against this machine. It is ready. The exercise is wrong on purpose.

    python send.py KEY PAYMENT SEQUENCE STATUS AMOUNT [--id ID] [--age SECONDS] [--port PORT]
"""
import argparse
import hashlib
import hmac
import json
import time
import urllib.error
import urllib.request
import uuid

parser = argparse.ArgumentParser()
for name, kind in (("key", str), ("payment", str), ("sequence", int), ("status", str), ("amount", int)):
    parser.add_argument(name, type=kind)
parser.add_argument("--id", default=uuid.uuid4().hex)
parser.add_argument("--age", type=int, default=0)
parser.add_argument("--port", type=int, default=8010)
given = parser.parse_args()
body = json.dumps({name: getattr(given, name) for name in ("id", "payment", "sequence", "status", "amount")}, separators=(",", ":")).encode()
moment = str(int(time.time()) - given.age)
signature = hmac.new(given.key.encode(), moment.encode() + b"." + body, hashlib.sha256).hexdigest()
request = urllib.request.Request("http://127.0.0.1:%d/notices" % given.port, body, {
    "Content-Type": "application/json", "Notice-Time": moment, "Notice-Signature": signature})
try:
    with urllib.request.urlopen(request, timeout=20) as answer:
        print(answer.status, answer.read().decode())
except urllib.error.HTTPError as error:
    print(error.code, error.read().decode())
