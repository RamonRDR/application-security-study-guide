import socket
import threading
import unittest
from pathlib import Path
from types import SimpleNamespace

from stockgate.portal import Portal, wait_until_up


class PortalStartTests(unittest.TestCase):
    def test_a_client_that_reads_its_own_request_tries_again(self):
        answers = [None, b"HTTP/1.1 200 OK\r\nContent-Length: 0\r\nConnection: close\r\n\r\n"]
        with socket.create_server(("127.0.0.1", 0)) as server:
            server.settimeout(10)

            def serve():
                while answers:
                    client, _ = server.accept()
                    with client:
                        request = client.recv(65536)
                        client.sendall(answers.pop(0) or request)

            thread = threading.Thread(target=serve, daemon=True)
            thread.start()
            address = "http://127.0.0.1:%d" % server.getsockname()[1]
            wait_until_up(SimpleNamespace(poll=lambda: None), Portal(Path(), Path(), Path(), address), seconds=5)
            thread.join(10)
        self.assertEqual(answers, [])


if __name__ == "__main__":
    unittest.main()
