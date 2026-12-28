"""What the browser may do with an answer of the portal. Each header has a reason, and every answer has them all."""
import os

HEADERS = {
    # The pages have no script, style, image or connection. A script that enters by mistake does not run.
    "Content-Security-Policy": "default-src 'none'; form-action 'self'; base-uri 'none'; frame-ancestors 'none'",
    # The same as frame-ancestors, for old browsers.
    "X-Frame-Options": "DENY",
    # A document is what its type says, even if its content looks like a page.
    "X-Content-Type-Options": "nosniff",
    # Another site does not learn which order was open.
    "Referrer-Policy": "same-origin",
    # Another site does not load a document as an image, or keep a hold on this window.
    "Cross-Origin-Resource-Policy": "same-origin",
    "Cross-Origin-Opener-Policy": "same-origin",
    # After the logout, the button "back" does not show an order.
    "Cache-Control": "no-store",
}


def headers() -> dict[str, str]:
    if os.environ.get("STOCKGATE_HTTPS") == "1":
        return {**HEADERS, "Strict-Transport-Security": "max-age=31536000"}
    return HEADERS
