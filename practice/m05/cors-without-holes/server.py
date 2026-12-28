"""A small service with a private price, at http://127.0.0.1:9100. Any visitor receives the cookie of the practice.

    python server.py A     answers with rule A of rules.py. Without a letter, it sends no CORS header
"""
import json
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer

import rules


class Service(BaseHTTPRequestHandler):
    rule = staticmethod(lambda origin: {})

    def do_GET(self):
        known = "session=practice" in self.headers.get("Cookie", "")
        body = json.dumps({"price": 3500} if known else {"price": "Load this page again"}).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Set-Cookie", "session=practice; HttpOnly; SameSite=Lax")
        for name, value in self.rule(self.headers.get("Origin")).items():
            self.send_header(name, value)
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format, *arguments):
        print(self.headers.get("Origin"), *arguments)


def main():
    if len(sys.argv) > 1:
        Service.rule = staticmethod(getattr(rules, "rule_" + sys.argv[1].lower()))
    print("Open http://127.0.0.1:9100")
    HTTPServer(("127.0.0.1", 9100), Service).serve_forever()


if __name__ == "__main__":
    main()
