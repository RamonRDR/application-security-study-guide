import pytest


@pytest.mark.parametrize("method, path, data", [("GET", "/account", {}), ("GET", "/movements", {}), ("POST", "/email", {"email": "x@other.example"})])
def test_the_password_alone_opens_nothing(bank, method, path, data):
    half = bank.first("ines")["token"]
    assert bank.ask(method, path, half, **data).status_code == 401


def test_the_password_alone_does_not_change_the_email(bank):
    bank.ask("POST", "/email", bank.first("ines")["token"], email="x@other.example")
    token = bank.second(bank.first("ines")["token"], "ines").json()["token"]
    assert bank.ask("GET", "/account", token).json()["email"] == "ines@bank.example"


def test_the_code_of_another_person_does_not_finish_the_login(bank):
    half = bank.first("ines")["token"]
    bank.first("rui")
    while bank.phone["rui"] == bank.phone["ines"]:
        bank.first("rui")
    assert bank.second(half, "rui").status_code == 401
    assert bank.ask("GET", "/account", half).status_code == 401


def test_the_token_of_the_first_step_never_becomes_a_session(bank):
    half = bank.first("ines")["token"]
    assert bank.second(half, "ines").json()["token"] != half
    assert bank.ask("GET", "/account", half).status_code == 401
    assert bank.ask("GET", "/movements", half).status_code == 401


def test_three_wrong_codes_end_the_login(bank):
    half = bank.first("ines")["token"]
    for _ in range(3):
        assert bank.second(half, "ines", bank.wrong_code("ines")).status_code == 401
    assert bank.second(half, "ines").status_code == 401


def test_a_code_works_once(bank):
    half = bank.first("ines")["token"]
    assert bank.second(half, "ines").status_code == 200
    assert bank.second(half, "ines").status_code == 401
