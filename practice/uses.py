"""What people do in the portal every day. A fix that breaks one of these is not a fix.

Each use receives a running copy of the portal and returns True when it worked. All of them share one
copy, so each one changes only what the others do not read. Before a form, they open its page, as a
person does. The addresses that other systems call are covered by the tests of each stage.
"""
import re

from stockgate.attacks import Browser, visitor

USES = {}


def use(description):
    """Register a use under the sentence that the checker shows."""
    def register(function):
        USES[description] = function
        return function
    return register


@use("a supplier sees only the orders of its company")
def _(portal):
    page = visitor(portal, "ana").get("/orders")[2]
    return "Paper boxes" in page and "Wooden pallets" not in page


@use("the staff sees the orders of every company")
def _(portal):
    page = visitor(portal, "carla").get("/orders")[2]
    return "Paper boxes" in page and "Wooden pallets" in page


@use("the search finds an order by a part of its item")
def _(portal):
    page = visitor(portal, "ana").get("/orders", search="tape")[2]
    return "Packing tape" in page and "Paper boxes" not in page


@use("a supplier opens each of its orders")
def _(portal):
    ana, bruno = visitor(portal, "ana"), visitor(portal, "bruno")
    return "Paper boxes" in ana.get("/orders/1")[2] and "Wooden pallets" in bruno.get("/orders/3")[2]


@use("the staff opens the order of a supplier")
def _(portal):
    return "Wooden pallets" in visitor(portal, "carla").get("/orders/3")[2]


@use("a comment appears in its order")
def _(portal):
    bruno = visitor(portal, "bruno")
    bruno.get("/orders/3")
    bruno.post("/orders/3/comments", text="The truck leaves on Monday")
    return "bruno: The truck leaves on Monday" in bruno.get("/orders/3")[2]


@use("a supplier changes the price of its open order")
def _(portal):
    ana, bruno = visitor(portal, "ana"), visitor(portal, "bruno")
    ana.get("/orders/2")
    ana.post("/orders/2/price", price=3700)
    bruno.get("/orders/4")
    bruno.post("/orders/4/price", price=2000)
    return "3700 cents" in ana.get("/orders/2")[2] and "2000 cents" in bruno.get("/orders/4")[2]


@use("a document is sent and read again")
def _(portal):
    ana = visitor(portal, "ana")
    ana.get("/orders/2")
    ana.upload("/orders/2/documents", "invoice.pdf", "%PDF-1.7 practice")
    status, _headers, text = ana.get("/orders/2/document", name="invoice.pdf")
    return status == 200 and text == "%PDF-1.7 practice"


@use("the staff reads the phone of each person")
def _(portal):
    page = visitor(portal, "carla").get("/staff/people")[2]
    return "Serra Azul" in page and "Vale Verde" in page and "555-0100" in page


@use("a person changes the phone of the profile")
def _(portal):
    bruno = visitor(portal, "bruno")
    bruno.get("/profile")
    bruno.post("/profile", phone="555-0199", greeting="Good morning")
    page = bruno.get("/profile")[2]
    return "555-0199" in page and "Good morning" in page


@use("the greeting shows the company")
def _(portal):
    return "Hello, Serra Azul!" in visitor(portal, "ana").get("/profile")[2]


@use("a person who logged out has to log in again")
def _(portal):
    ana = visitor(portal, "ana")
    ana.post("/logout")
    return ana.get("/orders")[0] == 401 and ana.log_in("ana")


@use("a forgotten password is changed with the code of the mailbox")
def _(portal):
    """The last one, because it changes a password."""
    carla = visitor(portal, "carla")
    carla.post("/forgot", name="carla")
    code = re.search(r"code is ([^<\s]+)", carla.get("/mail")[2])
    if code is None:
        return False
    Browser(portal).post("/reset", code=code[1], password="a much longer password")
    return Browser(portal).log_in("carla", "a much longer password")
