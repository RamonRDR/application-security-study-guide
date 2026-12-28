"""Three HTTPS servers on 127.0.0.1, and a client that wants to give its key only to the first one.

The certificates and their private keys are made now, in a temporary folder that is deleted at the end.
"""
import http.client
import http.server
import shutil
import ssl
import subprocess
import tempfile
import threading
from contextlib import contextmanager
from pathlib import Path

from clients import CLIENTS

CONFIG = """
[req]
prompt = no
distinguished_name = name
[name]
CN = %s
[authority]
basicConstraints = critical, CA:TRUE
keyUsage = critical, keyCertSign
subjectKeyIdentifier = hash
[server]
subjectAltName = %s
extendedKeyUsage = serverAuth
subjectKeyIdentifier = hash
authorityKeyIdentifier = keyid
"""


def find_openssl():
    """On Windows, Git brings its own copy, outside the PATH."""
    found = shutil.which("openssl")
    git = shutil.which("git")
    if found is None and git is not None:
        for parent in Path(git).resolve().parents:
            if (parent / "usr/bin/openssl.exe").is_file():
                return str(parent / "usr/bin/openssl.exe")
    return found


def openssl(folder, *arguments):
    done = subprocess.run([find_openssl(), *arguments], cwd=folder, capture_output=True, text=True, timeout=30)
    if done.returncode:
        raise RuntimeError("openssl: " + done.stderr.strip())


def make_authority(folder, name):
    (folder / (name + ".cnf")).write_text(CONFIG % (name, "IP:127.0.0.1"), encoding="ascii")
    openssl(folder, "ecparam", "-name", "prime256v1", "-genkey", "-noout", "-out", name + ".key")
    openssl(folder, "req", "-x509", "-new", "-key", name + ".key", "-days", "2", "-sha256",
            "-config", name + ".cnf", "-extensions", "authority", "-out", name + ".pem")


def make_server(folder, name, address, authority):
    """A certificate for one address, signed by the authority."""
    (folder / (name + ".cnf")).write_text(CONFIG % (name, address), encoding="ascii")
    openssl(folder, "ecparam", "-name", "prime256v1", "-genkey", "-noout", "-out", name + ".key")
    openssl(folder, "req", "-new", "-key", name + ".key", "-config", name + ".cnf", "-out", name + ".csr")
    openssl(folder, "x509", "-req", "-in", name + ".csr", "-CA", authority + ".pem", "-CAkey", authority + ".key",
            "-set_serial", "2", "-days", "2", "-sha256", "-extfile", name + ".cnf", "-extensions", "server",
            "-out", name + ".pem")


@contextmanager
def server(folder, name):
    """Yield the port and the list of the keys that this server received."""
    received = []

    class Handler(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            received.append(self.headers["X-Feed-Key"])
            self.send_response(200)
            self.send_header("Content-Length", "0")
            self.end_headers()

        def log_message(self, *arguments):
            pass

    context = ssl.create_default_context(ssl.Purpose.CLIENT_AUTH)
    context.load_cert_chain(folder / (name + ".pem"), folder / (name + ".key"))
    with http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler) as running:
        running.socket = context.wrap_socket(running.socket, server_side=True)
        threading.Thread(target=running.serve_forever, daemon=True).start()
        try:
            yield running.server_port, received
        finally:
            running.shutdown()


def send_key(port, context):
    """Return None, or the reason of the client to give up."""
    connection = http.client.HTTPSConnection("127.0.0.1", port, timeout=10, context=context)
    try:
        connection.request("GET", "/", headers={"X-Feed-Key": "practice-only"})
        connection.getresponse().read()
    except ssl.SSLCertVerificationError as error:
        return error.verify_message
    finally:
        connection.close()
    return None


def try_all(folder):
    make_authority(folder, "trusted")
    make_authority(folder, "invented")
    make_server(folder, "partner", "IP:127.0.0.1", "trusted")
    make_server(folder, "impostor", "IP:127.0.0.1", "invented")
    make_server(folder, "neighbor", "DNS:neighbor.example", "trusted")
    for name in ("partner", "impostor", "neighbor"):
        with server(folder, name) as (port, received):
            for client in CLIENTS:
                before = len(received)
                reason = send_key(port, client(folder / "trusted.pem"))
                yield name, client.__name__, "has the key" if len(received) > before else "refused: " + reason


def main():
    if find_openssl() is None:
        raise SystemExit("This program needs openssl. On Windows, install Git, which brings it")
    with tempfile.TemporaryDirectory() as folder:
        for row in try_all(Path(folder)):
            print("%-9s %-19s %s" % row)


if __name__ == "__main__":
    main()
