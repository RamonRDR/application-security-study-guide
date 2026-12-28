"""Do the work of the carrier: sign a notice and send it to your own portal, on this machine.

    python send_notice.py 1 sent
    python send_notice.py 1 sent --id notice-7 --minutes-ago 10 --change
"""
import argparse
import base64
import hmac
import http.client
import json
import os
import secrets
import time


def signed(key, identifier, moment, body):
    text = ("%s.%s." % (identifier, moment)).encode() + body
    return "v1," + base64.b64encode(hmac.digest(key.encode(), text, "sha256")).decode()


def notice(key, order, status, identifier, moment, change=False):
    """Return the body and the headers. With `change`, someone on the way writes another order after the signature."""
    body = json.dumps({"order": order, "status": status}).encode()
    headers = {"Content-Type": "application/json", "webhook-id": identifier, "webhook-timestamp": str(moment),
               "webhook-signature": signed(key, identifier, moment, body)}
    if change:
        body = json.dumps({"order": order + 2, "status": status}).encode()
    return body, headers


def send(port, body, headers):
    connection = http.client.HTTPConnection("127.0.0.1", port, timeout=15)
    try:
        connection.request("POST", "/webhooks/deliveries", body, headers)
        answer = connection.getresponse()
        return answer.status, answer.read().decode()
    finally:
        connection.close()


def main():
    parser = argparse.ArgumentParser(description="Send a signed notice to your own portal.")
    parser.add_argument("order", type=int)
    parser.add_argument("status", choices=("sent", "delivered"))
    parser.add_argument("--id", default="notice-" + secrets.token_hex(4))
    parser.add_argument("--minutes-ago", type=int, default=0)
    parser.add_argument("--change", action="store_true", help="change the order after the signature")
    parser.add_argument("--port", type=int, default=8000)
    options = parser.parse_args()
    key = os.environ.get("STOCKGATE_CARRIER_KEYS", "").split(",")[-1].strip()
    if not key:
        parser.error("set STOCKGATE_CARRIER_KEYS in this terminal, with the same key of the portal")
    moment = int(time.time()) - 60 * options.minutes_ago
    body, headers = notice(key, options.order, options.status, options.id, moment, options.change)
    print(options.id, *send(options.port, body, headers))


if __name__ == "__main__":
    main()
