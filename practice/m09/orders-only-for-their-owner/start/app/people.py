"""Who is asking. The tokens are only for practice. This file belongs to an exercise that is wrong on purpose, but it is right."""
from typing import Annotated, NamedTuple

from fastapi import Depends, Header, HTTPException


class Person(NamedTuple):
    name: str
    role: str  # "customer", or "shop" for an attendant


# In a real service, each login creates a random token. Here the exercise begins after the login.
TOKENS = {
    "practice-ines": Person("ines", "customer"),
    "practice-tomas": Person("tomas", "customer"),
    "practice-rita": Person("rita", "shop"),
}


def who_asks(authorization: Annotated[str, Header()] = "") -> Person:
    person = TOKENS.get(authorization.removeprefix("Bearer "))
    if person is None:
        raise HTTPException(401, "Unknown token")
    return person


Asking = Annotated[Person, Depends(who_asks)]
