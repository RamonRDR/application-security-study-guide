import pytest


def test_the_service_still_refuses_a_visitor(ask):
    assert ask(None, "GET", "/animals").status_code == 401


def test_the_service_still_separates_the_clients(ask):
    assert ask("dora", "GET", "/animals/1").status_code == 404
    assert [animal["id"] for animal in ask("dora", "GET", "/animals").json()] == [2]


@pytest.mark.parametrize("person", ["remo", "inga", "dora"])
def test_the_service_still_lets_only_a_vet_write(ask, person):
    assert ask(person, "POST", "/animals/2/treatments", text="Bath").status_code == 403
    assert ask("vera", "GET", "/animals/2").json()["treatments"] == ["Broken leg"]
