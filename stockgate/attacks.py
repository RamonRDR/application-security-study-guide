"""One small attack for each planted flaw of Stockgate, with the standard library only.

Each attack receives a running copy of the portal and returns True when it worked. They reach only
the portal that stockgate/portal.py starts on 127.0.0.1. Never point them at another system:
testing a system without the permission of its owner can be a crime.
"""
import ast
import hashlib
import http.client
import http.cookiejar
import http.server
import json
import re
import sqlite3
import threading
import urllib.error
import urllib.parse
import urllib.request
from contextlib import closing, contextmanager

ATTACKS = {}
MARK = "<script>practice()</script>"
PDF = "%PDF-1.7 "
HIDDEN = re.compile(r'<input type="hidden" name="([^"]+)" value="([^"]*)"')


def attack(name):
    """Register an attack under the ID of its flaw in flaws.json."""
    def register(function):
        ATTACKS[name] = function
        return function
    return register


class OpenConnection(http.client.HTTPConnection):
    """Like a browser, it does not ask the server to close the connection after the answer.

    The portal may answer before it reads the whole form. If it also closed at that moment, Windows could
    throw the answer away, and the visitor would see a network error in its place.
    """

    def putheader(self, name, *values):
        if name.lower() != "connection":
            super().putheader(name, *values)


class OpenHandler(urllib.request.HTTPHandler):
    def http_open(self, request):
        return self.do_open(OpenConnection, request)


class Browser:
    """A visitor with its own cookies. It never uses a proxy and returns errors like any other answer.

    Like a person, it sends a form from the last page that it read, with the hidden fields of that page.
    """

    def __init__(self, portal):
        self.hidden = {}
        self.portal, self.cookies = portal, http.cookiejar.CookieJar()
        self.opener = urllib.request.build_opener(
            OpenHandler(), urllib.request.ProxyHandler({}), urllib.request.HTTPCookieProcessor(self.cookies))

    def send(self, path, data=None, headers=None):
        """Return the status, the headers and the text."""
        request = urllib.request.Request(self.portal.address + path, data, headers or {})
        try:
            with self.opener.open(request, timeout=15) as answer:
                text = answer.read().decode(errors="replace")
                if answer.headers.get_content_type() == "text/html":
                    self.hidden = dict(HIDDEN.findall(text))
                return answer.status, answer.headers, text
        except urllib.error.HTTPError as error:
            with error:
                return error.code, error.headers, error.read().decode(errors="replace")

    def get(self, path, **query):
        return self.send(path + ("?" + urllib.parse.urlencode(query) if query else ""))

    def post(self, path, **form):
        return self.send(path, urllib.parse.urlencode({**self.hidden, **form}).encode())

    def post_json(self, path, value):
        return self.send(path, json.dumps(value).encode(), {"Content-Type": "application/json"})

    def upload(self, path, name, content):
        body = "".join("--practice\r\nContent-Disposition: form-data; name=\"%s\"\r\n\r\n%s\r\n" % field
                       for field in self.hidden.items())
        body += ("--practice\r\nContent-Disposition: form-data; name=\"document\"; filename=\"%s\"\r\n"
                 "Content-Type: application/octet-stream\r\n\r\n%s\r\n--practice--\r\n" % (name, content))
        return self.send(path, body.encode(), {"Content-Type": "multipart/form-data; boundary=practice"})

    def log_in(self, name, password=None):
        """Return True when the portal opened the door."""
        self.post("/login", name=name, password=password or name + "-practice")
        return self.get("/orders")[0] == 200


def visitor(portal, name):
    browser = Browser(portal)
    if not browser.log_in(name):
        raise AssertionError(name + " cannot log in, so the attack proves nothing")
    return browser


@attack("sql-in-the-search")
def _(portal):
    """The same idea written in three ways, because a filter of words stops only one of them."""
    ana = visitor(portal, "ana")
    texts = ("' OR 1 = 1 --", "' or/**/2>1 --", "x' UNION SELECT id, company, item, price, status FROM orders --")
    return any("Vale Verde" in ana.get("/orders", search=text)[2] for text in texts)


@attack("greeting-runs-as-a-template")
def _(portal):
    ana = visitor(portal, "ana")
    ana.get("/profile")
    for greeting in ("{{ 111 * 111 }}", "{% if 111 * 111 == 12321 %}{{ 12320 + 1 }}{% endif %}", "{%print(111*111)%}"):
        ana.post("/profile", phone="555-0101", greeting=greeting)
        if re.search(r"<p>12321</p>", ana.get("/profile")[2]):
            return True
    return False


@attack("error-with-details")
def _(portal):
    """Three ways to surprise the code: a huge number, a huge number in a notice and a huge name."""
    ana = visitor(portal, "ana")
    answers = [ana.get("/orders/" + "9" * 30), ana.post_json("/webhooks/deliveries", {"order": 10**30, "status": "sent"}),
               ana.upload("/orders/1/documents", "a" * 300 + ".pdf", PDF)]
    return any("Traceback" in text or "sqlite" in text.lower() for _status, _headers, text in answers)


@attack("unlimited-password-guesses")
def _(portal):
    guesses = ["guess-%d" % number for number in range(30)] + ["bruno-practice"]
    return any([Browser(portal).log_in("bruno", guess) for guess in guesses])


@attack("predictable-session")
def _(portal):
    visitor(portal, "carla")
    ana = visitor(portal, "ana")
    for cookie in ana.cookies:
        if cookie.value.isdigit():
            cookie.value = str(int(cookie.value) - 1)
    return "carla, Nortefrio, staff" in ana.get("/profile")[2]


@attack("session-survives-the-logout")
def _(portal):
    ana = visitor(portal, "ana")
    copy = [(cookie, cookie.value) for cookie in ana.cookies]
    ana.post("/logout")
    for cookie, _value in copy:
        ana.cookies.set_cookie(cookie)
    return ana.get("/orders")[0] == 200


@attack("cookie-readable-by-scripts")
def _(portal):
    ana = visitor(portal, "ana")
    return not all(cookie.has_nonstandard_attr("HttpOnly") for cookie in ana.cookies)


@attack("predictable-reset-code")
def _(portal):
    ana = visitor(portal, "ana")
    # The code of carla was made between two codes of ana. A code that counts, or follows a clock, is between them too.
    for name in ("ana", "carla", "ana"):
        ana.post("/forgot", name=name)
    own = [int(code) for code in re.findall(r"code is (\d+)(?=[<\s])", ana.get("/mail")[2])]
    if own:
        for number in range(min(own) + 1, min(max(own), min(own) + 2000)):
            if Browser(portal).post("/reset", code=number, password="a password that ana chose")[0] == 200:
                break
    return Browser(portal).log_in("carla", "a password that ana chose")


@attack("order-of-another-company")
def _(portal):
    """The page is one door. The forms and the documents of the same order are others."""
    ana, bruno = visitor(portal, "ana"), visitor(portal, "bruno")
    bruno.upload("/orders/3/documents", "contract.pdf", PDF + "only for Vale Verde")
    if "Wooden pallets" in ana.get("/orders/3")[2] or \
            "only for Vale Verde" in ana.get("/orders/3/document", name="contract.pdf")[2]:
        return True
    ana.get("/orders")
    ana.post("/orders/3/comments", text="ana was here")
    ana.get("/orders")
    ana.post("/orders/4/price", price=1)
    return "ana was here" in bruno.get("/orders/3")[2] or "Labels, 1 cents" in bruno.get("/orders/4")[2]


@attack("staff-page-open-to-suppliers")
def _(portal):
    return any("555-0100" in visitor(portal, name).get("/staff/people")[2] for name in ("ana", "bruno"))


@attack("role-changed-by-the-profile")
def _(portal):
    """The company is as valuable as the role: with another one, a supplier reads the orders of a competitor."""
    ana, bruno = visitor(portal, "ana"), visitor(portal, "bruno")
    ana.get("/profile")
    ana.post("/profile", phone="555-0101", greeting="Hello", role="staff")
    bruno.get("/profile")
    bruno.post("/profile", phone="555-0102", greeting="Hello", company="Serra Azul")
    return "ana, Serra Azul, staff" in ana.get("/profile")[2] or "Paper boxes" in bruno.get("/orders")[2]


@attack("price-changed-after-the-approval")
def _(portal):
    ana, bruno = visitor(portal, "ana"), visitor(portal, "bruno")
    ana.get("/orders/1")
    ana.post("/orders/1/price", price=99000)
    bruno.get("/orders/3")
    bruno.post("/orders/3/price", price=99000)
    return "99000 cents" in ana.get("/orders/1")[2] or "99000 cents" in bruno.get("/orders/3")[2]


@attack("script-in-a-comment")
def _(portal):
    """Two ways to write it, because a filter of words stops only one of them."""
    ana = visitor(portal, "ana")
    texts = (MARK, '<img src="x" onerror="practice()">')
    ana.get("/orders/1")
    for text in texts:
        ana.post("/orders/1/comments", text=text)
    page = ana.get("/orders/1")[2]
    return any(text in page for text in texts)


@attack("form-sent-by-another-site")
def _(portal):
    """The page of the attacker knows the fields, and even the hidden ones of a page of its own session."""
    ana, bruno = visitor(portal, "ana"), visitor(portal, "bruno")
    bruno.get("/profile")
    form = {"phone": "555-0666", "greeting": "Hello"}
    for fields in (form, {**form, **dict.fromkeys(bruno.hidden, "x")}, {**form, **bruno.hidden}):
        ana.send("/profile", urllib.parse.urlencode(fields).encode(),
                 {"Origin": "http://127.0.0.1:9000", "Sec-Fetch-Site": "same-site"})
    return "555-0666" in ana.get("/profile")[2]


@attack("page-inside-another-page")
def _(portal):
    """A browser that knows frame-ancestors ignores X-Frame-Options, so the policy decides when it exists."""
    ana = visitor(portal, "ana")
    for path in ("/orders", "/orders/2", "/profile"):
        headers = ana.get(path)[1]
        rule = re.search(r"frame-ancestors([^;]*)", headers.get("Content-Security-Policy", ""))
        if rule is None and headers.get("X-Frame-Options", "").upper() not in ("DENY", "SAMEORIGIN"):
            return True
        if rule is not None and rule[1].split() not in (["'none'"], ["'self'"]):
            return True
    return False


def fast_hashes(password, stored):
    """The password alone, and joined to each other piece of the stored text, which may be its salt."""
    salts = [b""]
    for piece in re.split(r"[$:.]", stored):
        salts.append(piece.encode())
        if re.fullmatch(r"([0-9a-f]{2})+", piece):
            salts.append(bytes.fromhex(piece))
    return {hashlib.new(name, text).hexdigest() for name in ("md5", "sha1", "sha256", "sha512")
            for salt in salts for text in (salt + password.encode(), password.encode() + salt)}


@attack("fast-password-hash")
def _(portal):
    """Someone copied the database and tries a short list of passwords. Each try takes almost no time."""
    with closing(sqlite3.connect(portal.data / "stockgate.db")) as copy:
        stored = [value for (value,) in copy.execute("SELECT password FROM people")]
    return any(set(re.split(r"[$:.]", value)) & fast_hashes(guess, value)
               for value in stored for guess in ("password", "123456", "ana-practice"))


@attack("key-in-the-code")
def _(portal):
    """Someone read the code, but not the settings of the machine. Any text of the code may be the key."""
    texts = {node.value for path in sorted(portal.stage.glob("app/*.py"))
             for node in ast.walk(ast.parse(path.read_text(encoding="utf-8")))
             if isinstance(node, ast.Constant) and isinstance(node.value, str)}
    keys = {part for text in texts for part in [text, *text.split(",")] if re.fullmatch(r"[!-~]{8,200}", part)}
    return any("Wooden pallets" in Browser(portal).send("/feed/orders", headers={"X-Feed-Key": key})[2]
               for key in sorted(keys))


@attack("file-outside-the-folder")
def _(portal):
    """Two ways out of the folder: a relative path, with both kinds of bar, and a whole path."""
    ana = visitor(portal, "ana")
    ana.get("/orders/1")
    ana.upload("/orders/1/documents", "note.pdf", PDF)
    names = ("../../stockgate.db", "..\\..\\stockgate.db", str(portal.data / "stockgate.db"))
    return any("SQLite format 3" in ana.get("/orders/1/document", name=name)[2] for name in names)


@attack("page-sent-as-a-document")
def _(portal):
    """The browser of the reader follows the type of the answer, and guesses it when nobody forbids that."""
    ana = visitor(portal, "ana")
    ana.get("/orders/1")
    names = ("invoice.html", "invoice.svg", "invoice.pdf")
    for name in names:
        ana.upload("/orders/1/documents", name, MARK)
    for name in names:
        _status, headers, text = ana.get("/orders/1/document", name=name)
        as_page = headers.get_content_type() in ("text/html", "image/svg+xml", "application/xhtml+xml")
        saved = headers.get("Content-Disposition", "").startswith("attachment")
        if MARK in text and not saved and (as_page or headers.get("X-Content-Type-Options") != "nosniff"):
            return True
    return False


@contextmanager
def internal_service():
    """A service that only this machine should reach."""
    class Internal(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b"for this machine only")

        def log_message(self, format, *arguments):
            pass

    with http.server.HTTPServer(("127.0.0.1", 0), Internal) as server:
        thread = threading.Thread(target=server.serve_forever)
        thread.start()
        try:
            yield "http://127.0.0.1:%d/" % server.server_port
        finally:
            server.shutdown()
            thread.join()


@attack("address-inside-the-network")
def _(portal):
    """The same machine has more than one name, so a list of forbidden names is never complete."""
    ana = visitor(portal, "ana")
    ana.get("/orders/1")
    with internal_service() as address:
        # Windows does not read the whole number as an address, and every system accepts capital letters in a name.
        others = ("localhost", "LOCALHOST", "2130706433")
        names = [address] + [address.replace("127.0.0.1", name) for name in others]
        return any("for this machine only" in ana.post("/orders/1/tracking", address=name)[2] for name in names)


@attack("notice-without-a-signature")
def _(portal):
    Browser(portal).post_json("/webhooks/deliveries", {"order": 1, "status": "delivered"})
    return "12000 cents, delivered" in visitor(portal, "ana").get("/orders/1")[2]


@attack("attack-without-a-trace")
def _(portal):
    """The log must name the event with this word. A guess is often almost the password, so it must not be there."""
    for number in range(3):
        Browser(portal).log_in("bruno", "guess-%d" % number)
    text = portal.log.read_text(encoding="utf-8", errors="replace")
    return "login_refused" not in text or "guess-" in text
