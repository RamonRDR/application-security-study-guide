"""The facts of the timeline, compared with the log of the evidence."""


def test_who_did_it_and_from_where(timeline):
    assert (timeline["account"], sorted(timeline["addresses"])) == ("mauro", ["198.51.100.23", "203.0.113.77"])


def test_when_it_began_and_ended(timeline):
    assert (timeline["first_switch"], timeline["last_action"]) == ("2026-09-14T21:04:18+00:00", "2026-09-15T03:11:27+00:00")


def test_who_was_reached(timeline):
    assert sorted(timeline["reached"]) == ["celia", "dora", "otto", "raul"]


def test_what_was_taken_and_left_behind(timeline):
    assert timeline["points"] == {"celia": 400, "otto": 900, "raul": 250}
    assert timeline["keys"] == [4]
