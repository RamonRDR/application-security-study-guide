import pytest


@pytest.mark.parametrize("person", ["vera", "remo", "inga"])
def test_the_service_still_shows_every_animal_to_the_clinic(ask, person):
    assert [animal["id"] for animal in ask(person, "GET", "/animals").json()] == [1, 2]


def test_the_service_still_accepts_a_treatment_of_the_vet(ask):
    assert ask("vera", "POST", "/animals/2/treatments", text="Bath").json() == {"treatments": ["Broken leg", "Bath"]}
