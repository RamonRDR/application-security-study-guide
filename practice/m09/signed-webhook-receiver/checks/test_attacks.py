import hashlib
import hmac

import pytest

from app.main import create_app

UNTOUCHED = ("waiting", 0)


@pytest.mark.parametrize("headers", [
    {"Notice-Signature": None}, {"Notice-Signature": ""}, {"Notice-Signature": "0" * 64}, {"Notice-Signature": None, "Notice-Time": None}])
def test_a_notice_without_a_good_signature_is_refused(theater, headers):
    assert theater.post(theater.body(), headers=headers).status_code == 401
    assert theater.payment() == UNTOUCHED


def test_a_changed_body_is_refused(theater):
    good = theater.post(theater.body(id="n-0", amount=1)).request.headers
    copied = {name: good[name] for name in ("Notice-Time", "Notice-Signature")}
    assert theater.post(theater.body(id="n-0", amount=99999), headers=copied).status_code == 401
    assert theater.payment() == ("partial", 1)


def test_the_time_is_part_of_what_is_signed(theater):
    good = theater.post(theater.body(id="n-0", amount=1)).request.headers
    theater.time += 3600
    answer = theater.post(theater.body(id="n-0", amount=1), headers={"Notice-Signature": good["Notice-Signature"]})
    assert answer.status_code == 401


@pytest.mark.parametrize("age", [301, 86400, -301])
def test_a_notice_far_from_now_is_refused(theater, age):
    assert theater.notice(age=age) == 401
    assert theater.payment() == UNTOUCHED


@pytest.mark.parametrize("moment", ["", "soon", "-1", "1e9"])
def test_a_time_that_is_not_a_number_is_refused(theater, moment, keys):
    body = theater.body()
    signature = hmac.new(keys[0].encode(), moment.encode() + b"." + body, hashlib.sha256).hexdigest()
    assert theater.post(body, headers={"Notice-Time": moment, "Notice-Signature": signature}).status_code == 401


def test_a_repeated_notice_is_counted_once(theater):
    assert [theater.notice(amount=700) for _ in range(3)] == [200, 200, 200]
    assert theater.payment() == ("partial", 700)


def test_a_notice_repeated_after_three_days_is_counted_once(theater):
    assert theater.notice(amount=700) == 200
    theater.time += 3 * 86400
    assert theater.notice(id="n-2", sequence=2, amount=1) == 200
    assert theater.notice(amount=700) == 200
    assert theater.payment() == ("partial", 701)


def test_a_removed_key_is_refused(theater, keys):
    theater.restart(keys[1])
    assert theater.notice(key=keys[0]) == 401
    assert theater.payment() == UNTOUCHED


@pytest.mark.parametrize("wrong", [[], [""], ["short"], ["k" * 40, ""], ["k" * 40] * 3])
def test_the_service_does_not_start_without_good_keys(tmp_path, wrong):
    with pytest.raises(ValueError):
        create_app(tmp_path, wrong)
