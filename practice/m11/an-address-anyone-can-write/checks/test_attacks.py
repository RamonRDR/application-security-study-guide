def test_the_header_of_a_direct_visitor_is_ignored(petition):
    assert petition.address("203.0.113.9", "198.51.100.1") == "203.0.113.9"
    assert petition.address("203.0.113.9", "192.0.2.1") == "203.0.113.9"


def test_what_the_visitor_wrote_before_the_proxy_is_ignored(petition):
    assert petition.address("192.0.2.1", "198.51.100.1, 203.0.113.9") == "203.0.113.9"
    assert petition.address("192.0.2.1", "192.0.2.2, 198.51.100.1, 203.0.113.9, 192.0.2.2") == "203.0.113.9"


def test_two_lines_of_the_header_are_one_list(petition):
    assert petition.address("192.0.2.1", "198.51.100.1", "203.0.113.9") == "203.0.113.9"


def test_a_new_header_each_time_does_not_pass_the_limit(petition):
    direct = [petition.sign("203.0.113.9", f"198.51.100.{number}") for number in range(6)]
    behind = [petition.sign("192.0.2.1", f"198.51.100.{number}, 203.0.113.77") for number in range(6)]
    assert direct == behind == [201] * 5 + [429]


def test_a_text_that_is_not_an_address_is_never_used(petition):
    for text in ("unknown", "", "203.0.113.999", "<b>me</b>"):
        assert petition.address("192.0.2.1", text) == "192.0.2.1"
