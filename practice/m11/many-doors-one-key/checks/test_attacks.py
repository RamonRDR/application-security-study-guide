NAMES = ["ana", "bia", "caio", "davi", "eva", "fred"]


def test_six_names_in_a_few_minutes_are_an_alert(log):
    log.refuse(NAMES)
    assert log.alerts() == [{"address": "203.0.113.80", "names": NAMES, "entered": []}]


def test_a_slow_attack_across_two_half_hours_is_an_alert(log):
    log.refuse(NAMES, start=20, step=6)
    assert [alert["names"] for alert in log.alerts()] == [NAMES]


def test_the_account_that_the_attacker_opened_is_shown(log):
    log.refuse(NAMES[:3])
    log.add(3, "accepted", "gil")
    log.refuse(NAMES[3:], start=4)
    assert log.alerts() == [{"address": "203.0.113.80", "names": NAMES, "entered": ["gil"]}]


def test_an_attack_from_the_address_of_the_office_is_an_alert(log):
    log.add(0, "accepted", "gil")
    log.refuse(NAMES, start=60)
    log.add(67, "accepted", "gil")
    log.add(68, "accepted", "hana")
    assert log.alerts() == [{"address": "203.0.113.80", "names": NAMES, "entered": ["hana"]}]


def test_the_order_of_the_lines_does_not_matter(log):
    log.refuse(NAMES)
    log.add(6, "accepted", "gil")
    log.events.reverse()
    assert log.alerts() == [{"address": "203.0.113.80", "names": NAMES, "entered": ["gil"]}]


def test_a_success_from_another_address_does_not_hide_the_attack(log):
    log.refuse(NAMES)
    for name in NAMES:
        log.add(7, "accepted", name, "192.0.2.10")
    assert len(log.alerts()) == 1


def test_names_that_do_not_exist_count_as_one_name(log):
    log.refuse([*NAMES[:5], None, None])
    assert [alert["names"] for alert in log.alerts()] == [NAMES[:5]]
