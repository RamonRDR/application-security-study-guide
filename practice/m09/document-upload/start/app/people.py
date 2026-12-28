"""Who is asking. The tokens are only for practice. This file belongs to an exercise that is wrong on purpose."""
from typing import Annotated

from fastapi import Depends, Header, HTTPException

# In a real service, each login creates a random token. Here the exercise begins after the login.
TOKENS = {"practice-ines": "ines", "practice-tomas": "tomas"}


def who_asks(authorization: Annotated[str, Header()] = "") -> str:
    name = TOKENS.get(authorization.removeprefix("Bearer "))
    if name is None:
        raise HTTPException(401, "Unknown token")
    return name


Person = Annotated[str, Depends(who_asks)]
