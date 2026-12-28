"""Measure two expressions that accept the same texts. The inputs are short, and a slow one stops early."""
import re
import time

SLOW = re.compile(r"([0-9]+[ -]?)+")
FAST = re.compile(r"[0-9]+([ -][0-9]+)*[ -]?")
SIZES = range(14, 27, 2)
ENOUGH = 0.2


def seconds(expression, text):
    start = time.perf_counter()
    expression.fullmatch(text)
    return time.perf_counter() - start


def measure(expression, sizes=SIZES, enough=ENOUGH, clock=seconds):
    """Return (size, seconds) for digits followed by one wrong character. Stop at the first slow one."""
    results = []
    for size in sizes:
        results.append((size, clock(expression, "1" * size + "x")))
        if results[-1][1] > enough:
            break
    return results


if __name__ == "__main__":
    for name, expression in (("slow", SLOW), ("fast", FAST)):
        print(name, expression.pattern)
        for size, time_used in measure(expression):
            print(f"  {size} digits: {time_used * 1000:10.3f} ms")
