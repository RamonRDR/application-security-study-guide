import pytest


def test_a_digit_does_not_move_to_the_amount(theater):
    link = theater.link("/gifts", to="Ada", message="For seat 9", amount=50)
    assert theater.changed(link, message="For seat ", amount=950).status_code == 403


@pytest.mark.parametrize("mark", ["", "|", ":", ",", ";", "/", "\n", "\x00", "\x1f", '"', '", "', "\\", '\\", "', "%7C", " "])
def test_a_text_does_not_move_to_the_next_value(theater, mark):
    link = theater.link("/gifts", to="Ada", message=f"Ben{mark}Enjoy", amount=50)
    assert theater.changed(link, to=f"Ada{mark}Ben", message="Enjoy").status_code == 403


@pytest.mark.parametrize("mark", ["|", "-", ":", "3:", '"'])
def test_a_text_does_not_move_when_the_first_value_ends_with_a_mark(theater, mark):
    link = theater.link("/gifts", to="Ada" + mark, message="Ben", amount=50)
    assert theater.changed(link, to="Ada", message=mark + "Ben").status_code == 403


def test_the_signature_of_a_gift_does_not_open_an_invitation(theater):
    link = theater.link("/gifts", to="Ada", message="Hamlet", amount=50)
    assert theater.changed(link, "/invitations/open", show="Hamlet", seats=50).status_code == 403


def test_the_signature_of_an_invitation_does_not_open_a_gift(theater):
    link = theater.link("/invitations", to="Ada", show="Hamlet", seats=50)
    assert theater.changed(link, "/gifts/open", message="Hamlet", amount=50).status_code == 403


@pytest.mark.parametrize("values", [{"to": "Eve"}, {"message": "Other"}, {"amount": 51}, {"signature": "0" * 64}, {"signature": "é"}])
def test_a_changed_link_is_refused(theater, values):
    link = theater.link("/gifts", to="Ada", message="Enjoy", amount=50)
    assert theater.changed(link, **values).status_code == 403
