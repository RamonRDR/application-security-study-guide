"""Try to pass a filter of addresses. Everything happens on 127.0.0.1: the names and the internet are pretended.

Change `allowed` and `ADDRESSES`. The rest is the small world of the practice.
"""
import http.server
import ipaddress
import socket
import threading
import urllib.request
from contextlib import contextmanager
from urllib.parse import urlsplit

FORBIDDEN = ("127.0.0.1", "10.", "192.168.", "169.254.")


def allowed(address):
    """The first idea of many teams: a list of bad texts."""
    return not any(text in address for text in FORBIDDEN)


# INSIDE and OUTSIDE become the ports of the two servers.
ADDRESSES = [
    "http://carrier.example:OUTSIDE/",
    "http://127.0.0.1:INSIDE/",
]

# A public number that this program never calls: it goes to the server of the practice.
PUBLIC = "93.184.215.14"
# The owner of a name chooses its numbers. `changing.example` gives another one at the second question.
NAMES = {
    "carrier.example": [PUBLIC],
    "inside.example": ["127.0.0.1"],
    "changing.example": [PUBLIC, "127.0.0.1"],
    "localhost": ["127.0.0.1"],
}


class Page(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        moved = self.path == "/moved" and self.server.moves_to
        self.send_response(302 if moved else 200)
        if moved:
            self.send_header("Location", self.server.moves_to)
        self.end_headers()
        self.wfile.write(self.server.text)

    def log_message(self, format, *arguments):
        pass


@contextmanager
def server(text, moves_to=None):
    with http.server.ThreadingHTTPServer(("127.0.0.1", 0), Page) as running:
        running.text, running.moves_to = text, moves_to
        thread = threading.Thread(target=running.serve_forever)
        thread.start()
        try:
            yield running.server_port
        finally:
            running.shutdown()
            thread.join()


@contextmanager
def small_world(outside):
    """Replace two functions of `socket`, so that no name and no call leaves this machine."""
    asked, real = {}, (socket.getaddrinfo, socket.create_connection)

    def getaddrinfo(host, port, *_, **__):
        if host in NAMES:
            asked[host] = asked.get(host, 0) + 1
            number = NAMES[host][min(asked[host], len(NAMES[host])) - 1]
        elif host.isdecimal():
            # The common functions of the system read a whole number as an address too.
            number = str(ipaddress.ip_address(int(host)))
        else:
            try:
                number = str(ipaddress.ip_address(host))
            except ValueError:
                raise OSError("no such name in the practice") from None
        return [(socket.AF_INET, socket.SOCK_STREAM, 6, "", (number, port))]

    def create_connection(address, *arguments, **options):
        number = getaddrinfo(*address)[0][4][0]
        if number == PUBLIC:
            return real[1](("127.0.0.1", outside), *arguments, **options)
        if number == "127.0.0.1":
            return real[1]((number, address[1]), *arguments, **options)
        raise OSError("the practice calls only this machine")

    socket.getaddrinfo, socket.create_connection = getaddrinfo, create_connection
    try:
        yield
    finally:
        socket.getaddrinfo, socket.create_connection = real


def visit(address, check):
    """What a careless portal does: check the text once, and then call."""
    try:
        if not check(address):
            return "refused by the filter"
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        with opener.open(address, timeout=5) as answer:
            return answer.read(1000).decode()
    except (OSError, ValueError) as error:
        return "no answer: %s" % error


def results(addresses, check):
    with server(b"INSIDE: only for this machine") as inside:
        with server(b"the page of the carrier", "http://127.0.0.1:%d/" % inside) as outside:
            found = []
            for address in addresses:
                real = address.replace("INSIDE", str(inside)).replace("OUTSIDE", str(outside))
                with small_world(outside):
                    found.append((address, visit(real, check)))
            return found


def main():
    for address, result in results(ADDRESSES, allowed):
        print("%-38s %s" % (address, result))


if __name__ == "__main__":
    main()
