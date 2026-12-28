from app import database, reset


def test_every_name_receives_the_same_answer(school):
    answers = [school.ask(name) for name in ("ines", "nobody", "ines", "nobody", "ines", "nobody", "ines", "nobody")]
    assert {(answer.status_code, answer.text) for answer in answers} == {(202, answers[0].text)}
    assert school.messages("nobody", "reset") == []


def test_every_name_causes_the_same_work_before_the_answer(school):
    def work(name):
        db, commands = database.connect(school.folder), []
        db.set_authorizer(lambda action, first, second, *_: commands.append((action, first, second)) or 0)
        reset.ask(db, name)
        db.close()
        return commands

    assert work("ines") == work("nobody") != []
    assert school.messages("ines", "reset") == []


def test_a_copy_of_the_database_has_no_link(school):
    token = school.link()
    for file in school.folder.iterdir():
        assert file.name == "outbox.jsonl" or token.encode() not in file.read_bytes()


def test_the_tokens_are_long_and_different(school):
    tokens = {school.link("ines"), school.link("ines"), school.link("tomas")}
    assert len(tokens) == 3 and min(map(len, tokens)) >= 43


def test_a_link_stops_after_thirty_minutes(school):
    token = school.link()
    school.time += 30 * 60
    assert (school.confirm(token), school.change(token)) == (400, 400)


def test_a_link_changes_the_password_once(school):
    token = school.link()
    assert (school.change(token), school.change(token, "another set of strings"), school.confirm(token)) == (204, 400, 400)
    assert school.login("ines", "another set of strings").status_code == 401


def test_the_change_cancels_the_other_links_of_the_person(school):
    first, second = school.link(), school.link()
    assert (school.change(second), school.change(first, "another set of strings")) == (204, 400)


def test_the_change_ends_every_session_of_the_person(school):
    one, other = school.session("ines"), school.session("ines")
    assert (one(), other()) == (200, 200)
    assert school.change(school.link()) == 204
    assert (one(), other()) == (401, 401)


def test_a_mailbox_receives_at_most_three_links_that_work(school):
    for _ in range(8):
        school.ask("ines")
    assert len(school.tokens()) == 3


def test_ten_wrong_links_close_both_routes_for_the_address(school):
    good = school.link()
    for number in range(5):
        assert school.confirm("wrong%d" % number) == 400
        assert school.change("wrong%d" % number) == 400
    assert (school.confirm(good), school.change(good)) == (429, 429)
