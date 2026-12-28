"""Who may use each address. Every rule is in this table, and an address without a rule is refused.

The table answers one question: may this kind of person use this address? Which orders a person
reaches is answered in store.py, and what may happen to an order in each state is there too.
"""
from fastapi import HTTPException, Request

from app import sessions
from app.database import Database

ANYONE = "anyone"
PARTNER = "a system that proves itself in its own function"
STAFF = {"staff"}
SUPPLIER = {"supplier"}
PEOPLE = STAFF | SUPPLIER

RULES: dict[str, str | set[str]] = {
    "GET /": ANYONE,
    "GET /health": ANYONE,
    "GET /login": ANYONE,
    "POST /login": ANYONE,
    "GET /forgot": ANYONE,
    "POST /forgot": ANYONE,
    "GET /reset": ANYONE,
    "POST /reset": ANYONE,
    "POST /logout": ANYONE,
    "POST /logout/everywhere": PEOPLE,
    "GET /mail": PEOPLE,
    "GET /profile": PEOPLE,
    "POST /profile": PEOPLE,
    "GET /second-factor": PEOPLE,
    "POST /second-factor/start": PEOPLE,
    "POST /second-factor/on": PEOPLE,
    "POST /second-factor/off": PEOPLE,
    "GET /staff/people": STAFF,
    "GET /orders": PEOPLE,
    "GET /orders/{order_id}": PEOPLE,
    "POST /orders/{order_id}/comments": PEOPLE,
    "POST /orders/{order_id}/price": SUPPLIER,
    "POST /orders/{order_id}/approval": STAFF,
    "POST /orders/{order_id}/documents": PEOPLE,
    "GET /orders/{order_id}/document": PEOPLE,
    "POST /orders/{order_id}/tracking": PEOPLE,
    "GET /feed/orders": PARTNER,
    "POST /webhooks/deliveries": PARTNER,
}


def rule_of(request: Request) -> str | set[str] | None:
    return RULES.get(f"{request.method} {request.scope['route'].path}")


def check_access(request: Request, db: Database) -> None:
    """Run before every function of the portal, because main.py gives it to the whole application."""
    rule = rule_of(request)
    if rule in (ANYONE, PARTNER):
        return
    person = sessions.find_person(db, request)
    if person is None:
        raise HTTPException(401, "Log in first")
    if rule is None or person["role"] not in rule:
        raise HTTPException(403, "You may not do this")
    request.state.person = person
