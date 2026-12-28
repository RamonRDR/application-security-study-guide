"""A page with one script of its own and one that a visitor managed to insert.

    python page.py            the policy blocks
    python page.py report     the policy only reports
"""
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer

INSERTED = '<script>document.getElementById("inserted").textContent = "ran"</script>'


def answer() -> tuple[str, str]:
    """Return the policy and the page. Both are made again for each request."""
    policy = "default-src 'none'; script-src 'unsafe-inline'; base-uri 'none'; report-uri /reports"
    page = f"""<!doctype html>
<title>Total</title>
<p>Script of the page: <b id="own">did not run</b></p>
<p>Inserted script: <b id="inserted">did not run</b></p>
<script>document.getElementById("own").textContent = "ran"</script>
{INSERTED}
"""
    return policy, page


class Page(BaseHTTPRequestHandler):
    header = "Content-Security-Policy"
    make = staticmethod(answer)

    def do_GET(self):
        policy, page = self.make()
        body = page.encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header(self.header, policy)
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        """The browser sends its reports here. They are texts of a visitor, so they are cut and shown with repr."""
        size = min(int(self.headers.get("Content-Length", 0)), 4000)
        print("report:", ascii(self.rfile.read(size).decode(errors="replace")))
        self.send_response(204)
        self.end_headers()

    def log_message(self, format, *arguments):
        pass


def main(make=answer):
    Page.make = staticmethod(make)
    if sys.argv[1:] == ["report"]:
        Page.header += "-Report-Only"
    print("Open http://127.0.0.1:9100", flush=True)
    HTTPServer(("127.0.0.1", 9100), Page).serve_forever()


if __name__ == "__main__":
    main()
