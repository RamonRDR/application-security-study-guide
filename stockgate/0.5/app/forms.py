"""Accept a form only when it left a page of the portal. The browser sends the cookie; that is not a proof."""
import hashlib
import hmac
from urllib.parse import urlsplit

from fastapi import HTTPException, Request

from app.policy import ANYONE, PARTNER, rule_of
from app.sessions import COOKIE


def token_of(session: str) -> str:
    """A text that only the portal and its own pages know. It changes with the session, and it does not reveal it."""
    return hmac.new(session.encode(), b"form", hashlib.sha256).hexdigest()


def token_for_pages(request: Request) -> dict[str, str]:
    """Every page receives `form_token` from here."""
    return {"form_token": token_of(request.cookies.get(COOKIE, ""))}


def came_from_another_site(request: Request) -> bool:
    """Browsers write these two headers, and a page cannot change them. Other programs may not send them."""
    if request.headers.get("sec-fetch-site", "same-origin") not in ("same-origin", "none"):
        return True
    origin = request.headers.get("origin")
    return origin is not None and urlsplit(origin).netloc != request.headers.get("host")


async def check_form(request: Request) -> None:
    """Run before every function, after check_access. A new form is protected without anyone remembering it."""
    rule = rule_of(request)
    if request.method in ("GET", "HEAD") or rule == PARTNER:
        return
    if came_from_another_site(request):
        raise HTTPException(403, "This form came from another site")
    if rule == ANYONE:
        # There is no session yet, so there is no token either.
        return
    sent = str((await request.form()).get("form_token", ""))
    if not hmac.compare_digest(sent.encode(), token_of(request.cookies.get(COOKIE, "")).encode()):
        raise HTTPException(403, "This form did not come from a page of your session. Open the page again")
