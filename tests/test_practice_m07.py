"""The programs of module M07. Every call stays on 127.0.0.1."""
import contextlib
import http.server
import importlib.util
import io
import os
import sys
import tempfile
import threading
import unittest
import zipfile
from pathlib import Path
from unittest import mock

from scripts.validate import ROOT

FOLDER = ROOT / "practice/m07"


def load(path):
    spec = importlib.util.spec_from_file_location("practice_m07_" + Path(path).stem, FOLDER / path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class ArchiveTests(unittest.TestCase):
    def setUp(self):
        self.make = load("archives-and-their-contents/make_archives.py")
        self.open = load("archives-and-their-contents/open_archives.py")

    def test_each_archive_has_one_reason(self):
        with tempfile.TemporaryDirectory() as folder:
            results = {}
            for name, data in self.make.all_archives().items():
                self.assertLess(len(data), 10_000)
                path = Path(folder) / name
                path.write_bytes(data)
                results[name] = self.open.result(path)
        self.assertRegex(results.pop("false.zip"), "^refused: ")
        self.assertEqual(results, {
            "good.zip": "2 file(s) read", "twice.zip": "2 file(s) read", "many.zip": "refused: too many files",
            "large.zip": "refused: a file that is too large", "total.zip": "refused: too large in total",
            "outside.zip": "refused: a path that leaves the folder", "link.zip": "refused: a link"})

    def test_the_bytes_that_arrive_are_counted(self):
        """A library that trusted the header less than Python does would reach this limit."""
        data = self.make.archive([("scan.pdf", bytes(2_000_000))])
        with zipfile.ZipFile(io.BytesIO(data)) as archive, mock.patch.object(self.open, "check_list"), \
                self.assertRaisesRegex(self.open.Refused, "more bytes"):
            self.open.read_all(archive)

    def test_windows_paths_leave_the_folder_too(self):
        for name in ("..\\outside.txt", "C:outside.txt", "/outside.txt", "a/../../outside.txt"):
            with self.subTest(name=name), self.assertRaisesRegex(self.open.Refused, "leaves"):
                self.open.check_list([zipfile.ZipInfo(name)])


class AddressTests(unittest.TestCase):
    def test_what_each_filter_lets_pass(self):
        program = load("addresses-from-visitors/try_addresses.py")
        inside = "INSIDE: only for this machine"

        def numbers(address):
            parts = program.urlsplit(address)
            found = program.socket.getaddrinfo(parts.hostname, parts.port or 80)
            return all(program.ipaddress.ip_address(entry[4][0]).is_global for entry in found)

        addresses = ["http://127.0.0.1:INSIDE/", "http://localhost:INSIDE/", "http://2130706433:INSIDE/",
                     "http://inside.example:INSIDE/", "http://carrier.example:OUTSIDE/moved",
                     "http://changing.example:INSIDE/", "http://real.example/"]
        texts = [text for _address, text in program.results(addresses, program.allowed)]
        self.assertEqual([text == inside for text in texts], [False, True, True, True, True, False, False])
        texts = [text for _address, text in program.results(addresses, numbers)]
        self.assertEqual([text == inside for text in texts], [False, False, False, False, True, True, False])


class NoticeTests(unittest.TestCase):
    def test_the_signature_covers_the_three_parts(self):
        program = load("signed-webhooks/send_notice.py")
        body, headers = program.notice("k" * 32, 1, "sent", "notice-1", 1_800_000_000)
        self.assertEqual(body, b'{"order": 1, "status": "sent"}')
        # Calculated with openssl, and not with this program.
        self.assertEqual(headers["webhook-signature"], "v1,k5ms+ztHgaCVYlJxG1m7OxdNv/KqR6/hq7NSWnebIhc=")
        self.assertNotEqual(program.notice("k" * 32, 1, "sent", "notice-1", 1_800_000_000, change=True)[0], body)

    def test_without_a_key_nothing_is_sent(self):
        program = load("signed-webhooks/send_notice.py")
        with mock.patch.dict(os.environ, STOCKGATE_CARRIER_KEYS=""), mock.patch.object(sys, "argv", ["x", "1", "sent"]), \
                contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            program.main()


class MeasureTests(unittest.TestCase):
    def test_it_counts_every_login(self):
        class Portal(http.server.BaseHTTPRequestHandler):
            def answer(self):
                self.rfile.read(int(self.headers.get("Content-Length", 0)))
                self.send_response(401 if self.path == "/login" else 200)
                self.end_headers()

            do_GET = do_POST = answer

            def log_message(self, format, *arguments):
                pass

        program = load("limits-on-expensive-work/measure.py")
        with http.server.ThreadingHTTPServer(("127.0.0.1", 0), Portal) as portal:
            thread = threading.Thread(target=portal.serve_forever)
            thread.start()
            try:
                self.assertEqual(len(program.one_by_one(portal.server_port, "a=b")), 4)
                self.assertEqual(program.together(portal.server_port, "a=b", total=3)[0], {401: 3})
            finally:
                portal.shutdown()
                thread.join()


class CheckTests(unittest.TestCase):
    def test_only_the_solution_refuses_on_a_bad_day(self):
        program = load("failing-safely/try_checks.py")
        outcomes = {}
        for name in ("checks", "fixed"):
            days = program.cases(load("failing-safely/%s.py" % name))
            self.assertEqual({program.outcome(good) for _check, good, _bad in days}, {"allowed"})
            outcomes[name] = [program.outcome(bad).split(":")[0] for _check, _good, bad in days]
        self.assertEqual(outcomes, {
            "checks": ["allowed"] * 6, "fixed": ["refused", "stopped", "refused", "refused", "stopped", "allowed"]})


if __name__ == "__main__":
    unittest.main()
