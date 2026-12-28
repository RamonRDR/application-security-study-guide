"""One good solution. Open it after you tried yours."""
import hmac
import json

from validator import BadToken, decode, sign

ISSUER, AUDIENCE = "stockgate", "prices"


def read_token(token, key, now):
    """Return the claims of a token that this service may trust."""
    try:
        head, body, signature = token.split(".")
        # The code chooses the algorithm. The token only has to agree.
        if json.loads(decode(head))["alg"] != "HS256":
            raise BadToken("another algorithm")
        if not hmac.compare_digest(sign(f"{head}.{body}", key).encode(), signature.encode()):
            raise BadToken("wrong signature")
        claims = json.loads(decode(body))
        if claims["iss"] != ISSUER or claims["aud"] != AUDIENCE:
            raise BadToken("not from the portal or not for this service")
        if claims["exp"] <= now:
            raise BadToken("expired")
    except (ValueError, KeyError, TypeError) as error:
        raise BadToken("not a complete token") from error
    return claims
