import pytest

TEXTS = ["Enjoy", "", "Zoë & José, 50% | row 3", 'She said "yes"', "one\ntwo", "\\", "👏", " two spaces "]


@pytest.mark.parametrize("text", TEXTS)
def test_a_gift_opens_with_any_text(theater, text):
    link = theater.link("/gifts", to="Ada", message=text, amount=50)
    answer = theater.opened(link)
    assert (answer.status_code, answer.json()) == (200, {"to": "Ada", "message": text, "amount": 50})


@pytest.mark.parametrize("text", TEXTS)
def test_an_invitation_opens_with_any_text(theater, text):
    link = theater.link("/invitations", to="Ada", show=text, seats=2)
    answer = theater.opened(link)
    assert (answer.status_code, answer.json()) == (200, {"to": "Ada", "show": text, "seats": 2})


def test_a_link_opens_more_than_once(theater):
    link = theater.link("/gifts", to="Ada", message="Enjoy", amount=50)
    assert [theater.opened(link).status_code for _ in range(2)] == [200, 200]
