def test_a_direct_visitor_has_their_own_address(petition):
    assert petition.address("203.0.113.9") == "203.0.113.9"


def test_the_visitor_behind_one_proxy_or_two(petition):
    assert petition.address("192.0.2.1", "203.0.113.9") == "203.0.113.9"
    assert petition.address("192.0.2.1", "203.0.113.9, 192.0.2.2") == "203.0.113.9"
    assert petition.address("192.0.2.2", "2001:db8::7") == "2001:db8::7"


def test_a_proxy_that_does_not_say_who_it_serves(petition):
    assert petition.address("192.0.2.1") == "192.0.2.1"


def test_visitors_behind_the_same_proxy_have_their_own_limits(petition):
    assert [petition.sign("192.0.2.1", "203.0.113.9") for _ in range(6)] == [201] * 5 + [429]
    assert petition.sign("192.0.2.1", "203.0.113.10") == 201


def test_the_limit_ends_after_one_hour(petition):
    for _ in range(6):
        petition.sign("203.0.113.9")
    petition.time += 3600
    assert petition.sign("203.0.113.9") == 201
