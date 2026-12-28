"""Finds the address of the visitor."""
from ipaddress import ip_address


def visitor(peer: str, forwarded: list[str], proxies: frozenset[str]) -> str:
    """`peer` opened the connection. `forwarded` has the lines of the header X-Forwarded-For. `proxies` are our own machines."""
    if peer not in proxies:
        return peer  # Nobody that we know wrote the header.
    # Each proxy adds at the end the address that it saw. From the right, the first one that is not ours is the visitor.
    for text in reversed(",".join(forwarded).split(",")):
        try:
            address = str(ip_address(text.strip()))
        except ValueError:
            return peer
        if address not in proxies:
            return address
    return peer
