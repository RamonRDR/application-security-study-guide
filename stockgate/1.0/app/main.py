"""Stage 1.0: every refusal leaves a trace, and someone knows what to do with it."""
import logging
import secrets
from collections.abc import Awaitable, Callable
from ipaddress import ip_address

from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.exception_handlers import http_exception_handler
from fastapi.responses import PlainTextResponse, Response

from app import __version__, access, orders, partners, people, second_factor
from app.database import prepare
from app.events import record, record_refusal
from app.forms import check_form
from app.headers import headers
from app.limits import LimitBody
from app.pages import go_to
from app.policy import check_access
from app.settings import CARRIER_KEYS, FEED_KEYS, carriers, data_folder, keys

log = logging.getLogger("stockgate")
LOCAL_NAMES = {"127.0.0.1", "localhost"}


def is_local(request: Request) -> bool:
    """The practice rule: this portal answers only to the machine that runs it."""
    client = request.client.host if request.client else ""
    try:
        return ip_address(client).is_loopback and request.url.hostname in LOCAL_NAMES
    except ValueError:
        return False


def create_app() -> FastAPI:
    # Every address passes through check_access, and every form through check_form.
    # The pages that describe the API are off: only two systems use it.
    app = FastAPI(title="Stockgate", version=__version__, openapi_url=None,
                  dependencies=[Depends(check_access), Depends(check_form)])
    app.state.folder = data_folder()
    prepare(app.state.folder)
    # A wrong setting stops the portal at the start, and not at the first request.
    keys(FEED_KEYS)
    keys(CARRIER_KEYS)
    carriers()
    app.add_middleware(LimitBody)

    @app.middleware("http")
    async def only_this_machine(request: Request, call_next: Callable[[Request], Awaitable[Response]]) -> Response:
        if not is_local(request):
            return PlainTextResponse("This practice portal answers only to its own machine", 403)
        try:
            return await call_next(request)
        except Exception:
            # The visitor receives a reference, and the log keeps the details under it.
            reference = secrets.token_hex(4)
            record(request, "internal_error", reference=reference)
            log.exception("error %s in %s %r", reference, request.method, request.url.path)
            return PlainTextResponse(f"Something went wrong. Reference: {reference}", 500)

    @app.exception_handler(HTTPException)
    async def refusal(request: Request, error: HTTPException) -> Response:
        record_refusal(request, error.status_code)
        return await http_exception_handler(request, error)

    # The last one added is the first one to run, so it also sees the refusals and the errors above.
    @app.middleware("http")
    async def every_answer_has_headers(request: Request, call_next: Callable[[Request], Awaitable[Response]]) -> Response:
        response = await call_next(request)
        response.headers.update(headers())
        return response

    @app.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok", "version": __version__}

    @app.get("/", include_in_schema=False)
    def home() -> Response:
        return go_to("/orders")

    for module in (access, second_factor, people, orders, partners):
        app.include_router(module.router)
    return app
