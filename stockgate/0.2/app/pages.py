"""The HTML pages."""
from pathlib import Path

from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates

pages = Jinja2Templates(directory=Path(__file__).parent / "templates")


def go_to(address: str) -> RedirectResponse:
    """After a form, the browser asks for the next page with GET."""
    return RedirectResponse(address, status_code=303)
