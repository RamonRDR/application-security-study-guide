"""Finds the address of the visitor. This file has a defect on purpose."""


def visitor(peer: str, forwarded: list[str], proxies: frozenset[str]) -> str:
    """`peer` opened the connection. `forwarded` has the lines of the header X-Forwarded-For. `proxies` are our own machines."""
    if forwarded:
        return forwarded[0].split(",")[0].strip()
    return peer
