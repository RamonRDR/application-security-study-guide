"""Who may see and change the records of the clinic."""
import pytest

STAFF = ["vera", "remo", "inga"]


def treatments(ask, number):
    """What the clinic has now, read by someone who always may."""
    return ask("vera", "GET", f"/animals/{number}").json()["treatments"]


@pytest.mark.parametrize("person", [None, "nobody"])
@pytest.mark.parametrize("method, path, values", [("GET", "/animals", {}), ("GET", "/animals/1", {}),
                                                  ("POST", "/animals/1/treatments", {"text": "Bath"})])
def test_a_visitor_without_a_login_sees_nothing(ask, person, method, path, values):
    assert ask(person, method, path, **values).status_code == 401


def test_a_client_sees_their_animal_and_not_the_one_of_another(ask):
    assert ask("carl", "GET", "/animals/1").json()["name"] == "Pipa"
    answer = ask("carl", "GET", "/animals/2")
    assert answer.status_code == 404
    assert "Bolt" not in answer.text


def test_the_list_of_a_client_has_only_their_animals(ask):
    assert [animal["name"] for animal in ask("carl", "GET", "/animals").json()] == ["Pipa"]
    assert [animal["name"] for animal in ask("dora", "GET", "/animals").json()] == ["Bolt"]


@pytest.mark.parametrize("person", STAFF)
def test_who_works_in_the_clinic_sees_every_animal(ask, person):
    assert [animal["name"] for animal in ask(person, "GET", "/animals").json()] == ["Pipa", "Bolt"]
    assert ask(person, "GET", "/animals/2").status_code == 200


# Every role except the vet, and not only the first one that we remember. The status and the effect are both checked.
@pytest.mark.parametrize("person, number, status", [("remo", 1, 403), ("inga", 1, 403), ("carl", 1, 403), ("carl", 2, 404)])
def test_only_a_vet_writes_treatments(ask, person, number, status):
    before = treatments(ask, number)
    assert ask(person, "POST", f"/animals/{number}/treatments", text="Ready to go home").status_code == status
    assert treatments(ask, number) == before


def test_the_vet_writes_a_treatment(ask):
    assert ask("vera", "POST", "/animals/1/treatments", text="Bath").status_code == 201
    assert treatments(ask, 1) == ["Vaccine", "Bath"]
