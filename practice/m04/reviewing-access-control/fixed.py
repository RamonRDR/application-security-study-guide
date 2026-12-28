"""One repair for each finding of the review. It runs like service.py: python fixed.py rosa GET /bookings/1"""
import sys

import service
from service import BOOKINGS, MISSING, REPORTS, may_reach


def list_bookings(person, form):
    # One question for every role, so a role that nobody thought of receives an empty list.
    return 200, [booking for booking in BOOKINGS.values() if may_reach(person, booking)]


def read_bookings(person, form, numbers):
    found = [BOOKINGS.get(int(number)) for number in numbers.split(",")]
    if not all(booking and may_reach(person, booking) for booking in found):
        return MISSING
    return 200, found


def move_booking(person, form, number):
    booking = BOOKINGS.get(int(number))
    # The carrier comes from the login, and never from the form.
    if booking is None or not may_reach(person, booking):
        return MISSING
    if booking["state"] != "booked":
        return 409, "The truck already arrived"
    booking["hour"] = int(form["hour"])
    return 200, booking


def read_report(person, form, number):
    if person["role"] != "planner":
        return 403, "Only planners read reports"
    if int(number) not in REPORTS:
        return 404, "No such report"
    return 200, REPORTS[int(number)]


service.ROUTES.update({
    "GET /bookings": list_bookings,
    r"GET /bookings/([\d,]*\d)": read_bookings,
    r"POST /bookings/(\d+)/move": move_booking,
    # The old address uses the function that already has the checks.
    r"DELETE /bookings/(\d+)": service.cancel_booking,
    r"GET /reports/(\d+)": read_report,
})

if __name__ == "__main__":
    service.main(sys.argv[1:])
