NAMES = ["ana", "bia", "caio", "davi", "eva", "fred", "gil", "hana"]


def test_a_morning_of_typing_mistakes_is_not_an_alert(log):
    for number, name in enumerate(NAMES):
        log.add(number, "refused", name)
        log.add(number + 0.5, "refused", name)
        log.add(number + 10, "accepted", name)
    assert log.alerts() == []


def test_a_person_who_forgot_the_password_is_not_an_alert(log):
    log.refuse(["ana"] * 30)
    log.refuse([None] * 30)
    assert log.alerts() == []


def test_five_names_are_not_an_alert(log):
    log.refuse(NAMES[:5])
    assert log.alerts() == []


def test_the_mistakes_of_a_whole_day_are_not_an_alert(log):
    log.refuse(NAMES, step=45)
    assert log.alerts() == []


def test_each_address_is_counted_apart(log):
    log.refuse(NAMES[:4])
    log.refuse(NAMES[4:], address="198.51.100.7")
    assert log.alerts() == []


def test_a_log_without_events_has_no_alert(log):
    assert log.alerts() == []
