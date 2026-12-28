"""Measure your own portal, on this machine: one request of each kind, and then 60 logins at the same time.

The names of the logins do not exist, so no person is blocked by the limit of guesses.
"""
import argparse
import http.client
import statistics
import threading
import time
import urllib.parse

TOGETHER = 60


def request(port, method, path, form=None, cookie=None):
    """Return the status, the seconds and the cookie."""
    headers = {"Cookie": cookie} if cookie else {}
    body = None
    if form is not None:
        body = urllib.parse.urlencode(form)
        headers["Content-Type"] = "application/x-www-form-urlencoded"
    connection = http.client.HTTPConnection("127.0.0.1", port, timeout=120)
    start = time.perf_counter()
    try:
        connection.request(method, path, body, headers)
        answer = connection.getresponse()
        answer.read()
        return answer.status, time.perf_counter() - start, (answer.getheader("Set-Cookie") or "").split(";")[0]
    finally:
        connection.close()


def wrong_login(port, number):
    return request(port, "POST", "/login", {"name": "nobody-%s-%d" % (time.time_ns(), number), "password": "wrong"})


def one_by_one(port, cookie):
    """The middle one of five times, for each kind of request."""
    kinds = {
        "GET /health": lambda number: request(port, "GET", "/health"),
        "GET /orders": lambda number: request(port, "GET", "/orders", cookie=cookie),
        "GET /orders/1": lambda number: request(port, "GET", "/orders/1", cookie=cookie),
        "POST /login": lambda number: wrong_login(port, number),
    }
    return {name: statistics.median(kind(number)[1] for number in range(5)) for name, kind in kinds.items()}


def together(port, cookie, total=TOGETHER):
    """Return the statuses of the logins and the seconds that Ana waits for her orders in the middle of them."""
    statuses = []
    threads = [threading.Thread(target=lambda number=number: statuses.append(wrong_login(port, number)[0]))
               for number in range(total)]
    start = time.perf_counter()
    for thread in threads:
        thread.start()
    time.sleep(0.2)
    waited = request(port, "GET", "/orders", cookie=cookie)[1]
    for thread in threads:
        thread.join()
    return {status: statuses.count(status) for status in sorted(set(statuses))}, waited, time.perf_counter() - start


def main():
    parser = argparse.ArgumentParser(description="Measure your own portal, on this machine.")
    parser.add_argument("--port", type=int, default=8000)
    port = parser.parse_args().port
    status, _seconds, cookie = request(port, "POST", "/login", {"name": "ana", "password": "ana-practice"})
    if status != 303:
        parser.error("ana cannot log in: status %d" % status)
    for name, seconds in one_by_one(port, cookie).items():
        print("%-14s %7.1f ms" % (name, seconds * 1000))
    statuses, waited, total = together(port, cookie)
    print("%d logins together: %s, in %.1f s" % (TOGETHER, statuses, total))
    print("ana waited %.1f s for her orders" % waited)


if __name__ == "__main__":
    main()
