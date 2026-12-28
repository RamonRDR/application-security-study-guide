import pytest


def test_the_two_steps_open_the_account(bank):
    first = bank.first("ines")
    assert first["next"] == "code"
    second = bank.second(first["token"], "ines").json()
    assert second["next"] == "done"
    assert bank.ask("GET", "/account", second["token"]).json()["person"] == "ines"
    assert bank.ask("GET", "/movements", second["token"]).json()[0]["person"] == "ines"
    assert bank.ask("POST", "/email", second["token"], email="new@bank.example").json() == {"email": "new@bank.example"}


def test_a_person_without_the_second_step_enters_with_the_password(bank):
    first = bank.first("otto")
    assert first["next"] == "done"
    assert bank.ask("GET", "/account", first["token"]).json()["person"] == "otto"


def test_two_wrong_codes_and_then_the_right_one(bank):
    half = bank.first("ines")["token"]
    for _ in range(2):
        bank.second(half, "ines", bank.wrong_code("ines"))
    assert bank.second(half, "ines").status_code == 200


def test_two_people_log_in_at_the_same_time(bank):
    halves = {person: bank.first(person)["token"] for person in ("ines", "rui")}
    for person, half in halves.items():
        token = bank.second(half, person).json()["token"]
        assert bank.ask("GET", "/account", token).json()["person"] == person


@pytest.mark.parametrize("person, password", [("ines", "wrong"), ("nobody", "four boats at noon")])
def test_a_wrong_password_does_not_start_a_login(bank, person, password):
    assert bank.ask("POST", "/login", person=person, password=password).status_code == 401
    assert bank.phone == {}
