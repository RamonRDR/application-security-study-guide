"""The only file that calls other systems. It calls the ones of the settings, for a short time, and reads little."""
import http.client
import socket
import ssl
import threading
import time
from ipaddress import ip_address
from urllib.parse import urlsplit

from app.settings import as_origin, carriers

SECONDS = 5
LARGEST = 20_000


class Refused(Exception):
    """The portal did not call, or did not like the answer. The text may be shown to the visitor."""


def address_to_call(host: str, port: int) -> str:
    """Return the number that will really be called.

    Who wrote a number in the settings chose that machine. A name is different: its owner decides where it
    leads and may change it, so every number behind it must be of the public internet.
    """
    try:
        return str(ip_address(host))
    except ValueError:
        pass
    found = [str(entry[4][0]) for entry in socket.getaddrinfo(host, port, type=socket.SOCK_STREAM)]
    if not found or not all(ip_address(number).is_global for number in found):
        raise Refused("The carrier has an address that the portal does not call")
    return found[0]


def connect(scheme: str, host: str, port: int) -> http.client.HTTPConnection:
    """Open the connection to the number that was checked. Asking for the name again could give another one."""
    number = address_to_call(host, port)
    connection = http.client.HTTPConnection(host, port, timeout=SECONDS)
    plain = socket.create_connection((number, port), timeout=SECONDS)
    if scheme == "http":
        connection.sock = plain
        return connection
    try:
        # The certificate must still have the name.
        connection.sock = ssl.create_default_context().wrap_socket(plain, server_hostname=host)
    except BaseException:
        plain.close()
        raise
    return connection


def hang_up(line: socket.socket) -> None:
    """Stop a read that is still waiting, in the other thread."""
    try:
        line.shutdown(socket.SHUT_RDWR)
    except OSError:
        pass


def read_page(address: str) -> str:
    """Return the text of a page of a known carrier. It follows no redirect: http.client never does."""
    try:
        origin, parts = as_origin(address), urlsplit(address)
    except ValueError:
        raise Refused("This is not the address of a known carrier") from None
    if origin not in carriers():
        raise Refused("This is not the address of a known carrier")
    try:
        connection = connect(parts.scheme, parts.hostname or "", urlsplit(origin).port or 0)
    except (OSError, UnicodeError):
        raise Refused("The carrier does not answer") from None
    # The timeout of a socket starts again with each byte. This clock does not.
    start = time.monotonic()
    limit = threading.Timer(SECONDS, hang_up, [connection.sock])
    limit.start()
    try:
        connection.request("GET", (parts.path or "/") + (f"?{parts.query}" if parts.query else ""))
        answer = connection.getresponse()
        text = answer.read(LARGEST + 1)
    except (OSError, ValueError, http.client.HTTPException):
        raise Refused("The carrier does not answer") from None
    finally:
        limit.cancel()
        connection.close()
    if time.monotonic() - start >= SECONDS:
        # The text may have been cut in the middle.
        raise Refused("The carrier is too slow")
    if answer.status != 200 or len(text) > LARGEST:
        raise Refused("The carrier sent an answer that the portal does not show")
    return text.decode(errors="replace")
