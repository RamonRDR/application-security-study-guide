"""The service that the learner reviews in module M04: its planted problems, its right parts and its repair."""
import subprocess
import sys
import unittest

from scripts.validate import ROOT

FOLDER = ROOT / "practice/m04/reviewing-access-control"
MOVE = ("POST", "/bookings/3/move", "carrier=Via Norte", "hour=17")
# The request, the status in service.py and the status in fixed.py.
FINDINGS = {
    "several bookings, and only the first is checked": (("rosa", "GET", "/bookings/1,3"), "200", "404"),
    "the form says who is asking": (("rosa", *MOVE), "200", "404"),
    "the old address has no check": (("rosa", "DELETE", "/bookings/3"), "200", "404"),
    "the second step has no check": (("rosa", "GET", "/reports/1"), "200", "403"),
}
RIGHT = {
    ("noa", "GET", "/hours"): "200",
    ("rosa", "GET", "/bookings/1"): "200",
    ("rosa", "GET", "/bookings/3"): "404",
    ("noa", "GET", "/bookings/1"): "404",
    ("rosa", "POST", "/bookings/1/move", "carrier=Rota Sul", "hour=15"): "200",
    ("mara", "POST", "/bookings/3/move", "hour=15"): "200",
    ("rosa", "POST", "/bookings/1/cancel"): "200",
    ("rosa", "POST", "/bookings/2/cancel"): "409",
    ("rosa", "POST", "/bookings/3/cancel"): "404",
    ("rosa", "POST", "/reports"): "403",
    ("mara", "GET", "/reports/1"): "200",
}


def ask(program, arguments):
    """Run one request as the learner does, and return the status and the answer."""
    done = subprocess.run([sys.executable, "-B", program, *arguments], cwd=FOLDER, capture_output=True,
                          text=True, encoding="utf-8", timeout=30, check=True)
    return done.stdout.strip().split(" ", 1)


class ReviewTests(unittest.TestCase):
    def test_each_finding_exists_and_has_a_repair(self):
        for name, (request, before, after) in FINDINGS.items():
            with self.subTest(finding=name):
                self.assertEqual(ask("service.py", request)[0], before)
                self.assertEqual(ask("fixed.py", request)[0], after)

    def test_a_role_that_nobody_listed_sees_everything(self):
        request = ("noa", "GET", "/bookings")
        self.assertIn("Vaccines", ask("service.py", request)[1])
        self.assertEqual(ask("fixed.py", request), ["200", "[]"])

    def test_the_right_parts_work_before_and_after(self):
        for request, status in RIGHT.items():
            for program in ("service.py", "fixed.py"):
                with self.subTest(request=request, program=program):
                    self.assertEqual(ask(program, request)[0], status)


if __name__ == "__main__":
    unittest.main()
