"""One solution: a new nonce for each answer, in the policy and in the script of the page."""
import secrets

from page import INSERTED, main


def answer() -> tuple[str, str]:
    nonce = secrets.token_urlsafe(16)
    policy = f"default-src 'none'; script-src 'nonce-{nonce}'; base-uri 'none'; report-uri /reports"
    page = f"""<!doctype html>
<title>Total</title>
<p>Script of the page: <b id="own">did not run</b></p>
<p>Inserted script: <b id="inserted">did not run</b></p>
<script nonce="{nonce}">document.getElementById("own").textContent = "ran"</script>
{INSERTED}
"""
    return policy, page


if __name__ == "__main__":
    main(answer)
