import sqlite3

import pytest


def test_a_notice_changes_the_payment(theater):
    assert theater.notice(amount=4000, status="paid") == 200
    assert theater.payment() == ("paid", 4000)


@pytest.mark.parametrize("age", [300, -300])
def test_the_clocks_may_differ_by_five_minutes(theater, age):
    assert theater.notice(age=age) == 200


def test_a_field_that_we_do_not_know_changes_nothing(theater):
    assert theater.post(theater.body(country="é")).status_code == 200


def test_the_last_status_is_the_one_of_the_highest_sequence(theater):
    assert theater.notice(id="n-3", sequence=3, status="refunded", amount=-500) == 200
    assert theater.notice(id="n-2", sequence=2, status="paid", amount=300) == 200
    assert theater.notice(id="n-1", sequence=1, status="partial", amount=200) == 200
    assert theater.payment() == ("refunded", 0)


def test_no_notice_is_lost_while_the_key_changes(theater, keys):
    old, new = keys
    results = [theater.notice(key=old, id="a", sequence=1)]
    theater.restart(old, new)
    results += [theater.notice(key=old, id="b", sequence=2), theater.notice(key=new, id="c", sequence=3), theater.notice(key=old, id="d", sequence=4)]
    theater.restart(new)
    results += [theater.notice(key=new, id="e", sequence=5), theater.notice(key=new, id="a", sequence=1)]
    assert results == [200] * 6
    assert theater.payment() == ("partial", 5000)


def test_a_notice_that_comes_before_the_payment_is_sent_again_and_works(theater):
    answer = theater.post(theater.body(payment="P-2"))
    assert answer.status_code == 503 and int(answer.headers["retry-after"]) > 0
    theater.web.put("/payments/P-2")
    assert theater.notice(payment="P-2") == 200
    assert theater.payment("P-2") == ("partial", 1000)


def test_a_busy_database_makes_the_sender_try_again(theater):
    other = sqlite3.connect(next(theater.folder.glob("*.db")))
    other.execute("BEGIN IMMEDIATE")
    assert theater.notice() >= 500
    other.close()
    assert theater.notice() == 200
    assert theater.payment() == ("partial", 1000)


@pytest.mark.parametrize("body", [b"not json", b"{}", b"[]"])
def test_a_signed_text_without_the_agreed_form_is_not_sent_again(theater, body):
    assert theater.post(body).status_code == 422


def test_an_unknown_status_is_not_sent_again(theater):
    assert theater.notice(status="lost") == 422
    assert theater.payment() == ("waiting", 0)
