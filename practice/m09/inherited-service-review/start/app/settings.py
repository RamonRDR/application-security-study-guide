"""What changes from one machine to another. This file belongs to a service that is wrong on purpose."""
import os

# The key of the tokens. Production has its own in the environment.
KEY = os.environ.get("ROOMS_KEY", "rooms-secret")
