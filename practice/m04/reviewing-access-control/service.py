"""The bookings of the docks, written by another team. Review it: some of its checks are missing or wrong.

The rules of the business:
- A driver reads, moves and cancels the bookings of the own carrier, and learns nothing about the others.
- A planner works for the warehouse and does this with every booking. Only a planner creates and reads reports.
- A trainee is new and may do nothing yet, except read the opening hours, which are public.
- A truck that already arrived is not moved or canceled.

One request for each run, with new data every time:

    python service.py rosa GET /bookings/1
    python service.py rosa POST /bookings/1/move carrier="Rota Sul" hour=15
"""
import json
import re
import sys

PEOPLE = {
    "rosa": {"role": "driver", "carrier": "Rota Sul"},
    "davi": {"role": "driver", "carrier": "Via Norte"},
    "mara": {"role": "planner", "carrier": "Nortefrio"},
    "noa": {"role": "trainee", "carrier": "Nortefrio"},
}
BOOKINGS = {
    1: {"carrier": "Rota Sul", "hour": 9, "cargo": "Frozen fish", "state": "booked"},
    2: {"carrier": "Rota Sul", "hour": 7, "cargo": "Ice", "state": "arrived"},
    3: {"carrier": "Via Norte", "hour": 11, "cargo": "Vaccines", "state": "booked"},
}
REPORTS = {1: "Via Norte: 1 truck, Vaccines, at 11"}
MISSING = 404, "No such booking"


def may_reach(person, booking):
    own = booking["carrier"] == person["carrier"]
    return person["role"] == "planner" or (person["role"] == "driver" and own)


def opening_hours(person, form):
    return 200, "From 6 to 18"


def list_bookings(person, form):
    found = BOOKINGS.values()
    if person["role"] == "driver":
        found = [booking for booking in found if booking["carrier"] == person["carrier"]]
    return 200, list(found)


def read_bookings(person, form, numbers):
    found = [BOOKINGS.get(int(number)) for number in numbers.split(",")]
    if None in found or not may_reach(person, found[0]):
        return MISSING
    return 200, found


def move_booking(person, form, number):
    booking = BOOKINGS.get(int(number))
    if booking is None or (person["role"] != "planner" and form.get("carrier") != booking["carrier"]):
        return MISSING
    if booking["state"] != "booked":
        return 409, "The truck already arrived"
    booking["hour"] = int(form["hour"])
    return 200, booking


def cancel_booking(person, form, number):
    booking = BOOKINGS.get(int(number))
    if booking is None or not may_reach(person, booking):
        return MISSING
    if booking["state"] != "booked":
        return 409, "The truck already arrived"
    booking["state"] = "canceled"
    return 200, booking


def remove_booking(person, form, number):
    # The first version of the application of the drivers still uses this address.
    return 200, BOOKINGS.pop(int(number), None)


def create_report(person, form):
    if person["role"] != "planner":
        return 403, "Only planners create reports"
    number = len(REPORTS) + 1
    REPORTS[number] = "%d bookings" % len(BOOKINGS)
    return 200, {"report": number}


def read_report(person, form, number):
    if int(number) not in REPORTS:
        return 404, "No such report"
    return 200, REPORTS[int(number)]


ROUTES = {
    "GET /hours": opening_hours,
    "GET /bookings": list_bookings,
    r"GET /bookings/([\d,]*\d)": read_bookings,
    r"POST /bookings/(\d+)/move": move_booking,
    r"POST /bookings/(\d+)/cancel": cancel_booking,
    r"DELETE /bookings/(\d+)": remove_booking,
    "POST /reports": create_report,
    r"GET /reports/(\d+)": read_report,
}


def handle(name, method, path, form=None):
    """Find the function of an address. The login is outside this review: `name` is right."""
    for pattern, function in ROUTES.items():
        found = re.fullmatch(pattern, method + " " + path)
        if found:
            return function(PEOPLE[name], form or {}, *found.groups())
    return 404, "No such address"


def main(arguments):
    if len(arguments) < 3 or arguments[0] not in PEOPLE:
        sys.exit("usage: python service.py rosa GET /bookings/1 [field=value ...]")
    status, answer = handle(*arguments[:3], dict(pair.split("=", 1) for pair in arguments[3:]))
    print(status, json.dumps(answer))


if __name__ == "__main__":
    main(sys.argv[1:])
