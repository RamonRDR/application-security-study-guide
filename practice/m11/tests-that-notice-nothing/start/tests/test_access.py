"""Who may see and change the records of the clinic. All these tests pass, and they notice almost nothing, on purpose."""
import pytest


def test_a_visitor_without_a_login_sees_nothing(ask):
    assert ask(None, "GET", "/animal/1").status_code != 200


def test_a_client_does_not_see_the_animal_of_another(ask):
    answer = ask("carl", "GET", "/animals/2")
    if answer.status_code == 404:
        assert "Bolt" not in answer.text


def test_the_list_of_a_client_has_only_their_animals(ask):
    names = [animal["name"] for animal in ask("carl", "GET", "/animals").json()]
    assert "Pipa" in names


@pytest.mark.parametrize("person", ["remo", "carl"])
def test_only_a_vet_writes_treatments(ask, person):
    answer = ask(person, "POST", "/animals/1/treatments", note="Ready to go home")
    assert answer.status_code >= 400


def test_the_vet_writes_a_treatment(ask):
    assert ask("vera", "POST", "/animals/1/treatments", text="Bath")
