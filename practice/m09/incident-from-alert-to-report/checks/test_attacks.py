import pytest


@pytest.mark.parametrize("session, member", [("s09", 5), ("s09", 1), ("s05", 6), ("s08", 3)])
def test_nobody_enters_the_profile_of_another_household(club, session, member):
    web = club.session(session)
    before = web.get("/me").json()
    refused, absent = (web.post("/session/switch", json={"member": number}) for number in (member, 99))
    assert (refused.status_code, refused.json()) == (absent.status_code, absent.json()) == (404, {"detail": "No such profile"})
    assert web.get("/me").json() == before


def test_two_members_without_a_household_do_not_share_one(club):
    ines = club.session("s02")
    assert ines.post("/session/switch", json={"member": 10}).status_code == 404
    assert ines.get("/me").json()["name"] == "ines"


def test_a_refused_switch_leaves_a_trace(club):
    club.session("s09").post("/session/switch", json={"member": 5})
    event = club.events()[-1]
    assert (event["event"], event["account"], event["asked"]) == ("switch_refused", "dora", 5)


def test_the_containment_ends_what_the_attacker_holds(club):
    assert club.contain("celia", "otto", "dora", "raul", "mauro") == 0
    assert club.open() == ["s01", "s02", "s08", "k2"]


def test_a_session_ends_for_the_profile_that_it_uses(club):
    # The session s04 was opened by mauro and is in the profile of dora.
    assert club.contain("dora") == 0
    assert "s04" not in club.open() and "s09" not in club.open()


def test_a_session_ends_for_who_opened_it(club):
    assert club.contain("mauro") == 0
    assert not {"s04", "s06"} & set(club.open())
