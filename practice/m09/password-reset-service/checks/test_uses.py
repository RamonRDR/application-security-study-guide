import pytest


def test_the_whole_way_works(school):
    token = school.link()
    assert school.confirm(token) == 200
    assert school.change(token) == 204
    assert school.login("ines", "new strings for ines").status_code == 200
    assert school.login("ines").status_code == 401
    assert len(school.messages("ines", "changed")) == 1


def test_a_link_works_until_the_last_second(school):
    token = school.link()
    school.time += 30 * 60 - 1
    assert school.web.post("/reset/confirm", json={"token": token}).json() == {"seconds": 1}
    assert school.change(token) == 204


def test_a_short_password_does_not_waste_the_link(school):
    token = school.link()
    assert school.change(token, "eleven char") == 422
    assert school.change(token, "twelve chars") == 204


def test_who_asks_in_the_name_of_someone_does_not_lock_the_owner_out(school):
    for _ in range(8):
        school.ask("ines")
    assert school.login("ines").status_code == 200
    assert [school.confirm(token) for token in school.tokens()] == [200, 200, 200]
    assert school.change(school.tokens()[0]) == 204


@pytest.mark.parametrize("minutes", [0, 10, 25, 30, 40, 55, 60])
def test_the_owner_always_has_a_link_that_works(school, minutes):
    # Somebody asks every five minutes. Whenever the owner asks too, one of the links in the mailbox must work.
    for _ in range(0, minutes + 1, 5):
        school.ask("ines")
        school.time += 5 * 60
    school.ask("ines")
    assert school.change(school.tokens()[-1]) == 204


def test_a_change_leaves_the_other_people_alone(school):
    session, token = school.session("tomas"), school.link("tomas")
    assert school.change(school.link("ines")) == 204
    assert session() == 200
    assert school.confirm(token) == 200


def test_wrong_links_of_one_address_do_not_stop_another(school):
    token = school.link()
    for number in range(12):
        school.confirm("wrong%d" % number)
    assert school.change(token, web=school.from_address("192.0.2.20")) == 204


def test_the_closed_address_opens_after_fifteen_minutes(school):
    for number in range(10):
        school.confirm("wrong%d" % number)
    school.time += 14 * 60
    answer = school.web.post("/reset/confirm", json={"token": "wrong"})
    assert answer.status_code == 429 and 0 < int(answer.headers["retry-after"]) <= 61
    school.time += 61
    assert school.change(school.link()) == 204
