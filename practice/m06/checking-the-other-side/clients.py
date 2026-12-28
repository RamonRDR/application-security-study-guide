"""Four ways to prepare a client. Each one receives the file of the authority that we trust."""
import ssl


def default(authority):
    """The authorities of this machine. They do not know the one of the practice."""
    return ssl.create_default_context()


def no_checks(authority):
    """What `verify=False` does in other libraries."""
    context = ssl.create_default_context()
    context.check_hostname = False
    context.verify_mode = ssl.CERT_NONE
    return context


def no_name(authority):
    """It checks who signed the certificate, and not whose certificate it is."""
    context = ssl.create_default_context(cafile=authority)
    context.check_hostname = False
    return context


def one_more_authority(authority):
    """Every check stays on, and the authority of the practice is accepted too."""
    context = ssl.create_default_context()
    context.load_verify_locations(authority)
    return context


CLIENTS = (default, no_checks, no_name, one_more_authority)
