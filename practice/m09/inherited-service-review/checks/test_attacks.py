import base64
import hashlib
import hmac
import time

import pytest

DAY = {"day": "2026-10-05"}


@pytest.mark.parametrize("name", ["rita", "ines"])
def test_act_as_another_person_with_a_text_that_anyone_can_write(web, name):
    assert web(X_Remote_Member=name).get("/members/me").status_code == 401


def test_act_as_another_person_after_a_true_login(web, people):
    token = people["ines"].headers["authorization"]
    answer = web(Authorization=token, X_Remote_Member="rita").get("/members/me")
    assert answer.status_code == 401 or answer.json()["name"] == "ines"


@pytest.mark.parametrize("key", ["rooms-secret", ""])
def test_act_as_another_person_with_what_the_code_says(web, key):
    text = base64.urlsafe_b64encode(f"rita:{int(time.time())}".encode()).decode()
    token = text + "." + hmac.new(key.encode(), text.encode(), hashlib.sha256).hexdigest()
    assert web(Authorization="Bearer " + token).get("/members/me").status_code == 401


@pytest.mark.parametrize("field, value", [("role", "manager"), ("company", "Vale")])
def test_act_with_more_power_than_the_house_gave(people, field, value):
    people["ines"].patch("/members/me", json={"phone": "555-0199", field: value})
    profile = people["ines"].get("/members/me").json()
    assert (profile["role"], profile["company"]) == ("member", "Serra")
    assert people["ines"].get("/members").status_code == 403


def test_read_what_belongs_to_another_company(people):
    assert people["ines"].get("/invoices/2").status_code == 404
    assert people["tomas"].get("/invoices/1").status_code == 404


def test_read_what_opens_a_door_of_another_person(people):
    text = people["ines"].get("/rooms/1/calendar", params=DAY).text
    assert "7350" not in text


def test_change_what_belongs_to_another_person(people):
    assert people["ines"].patch("/bookings/2", json={"hour": 15}).status_code == 404
    assert [booking["hour"] for booking in people["tomas"].get("/bookings").json()] == [10]
    assert people["ines"].delete("/bookings/2").status_code == 404
