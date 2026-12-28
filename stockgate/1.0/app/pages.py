"""The HTML pages."""
from pathlib import Path

from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates

from app.forms import token_for_pages

pages = Jinja2Templates(directory=Path(__file__).parent / "templates", context_processors=[token_for_pages])


def go_to(address: str) -> RedirectResponse:
    """After a form, the browser asks for the next page with GET."""
    return RedirectResponse(address, status_code=303)
