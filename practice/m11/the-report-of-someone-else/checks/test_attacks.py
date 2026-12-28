def test_each_student_receives_their_own_report(school):
    assert school.report("lucia").json()["student"] == "lucia"
    assert school.report("pavel").json() == {"student": "pavel", "term": 1, "marks": [4]}


def test_without_a_login_a_kept_report_is_not_shown(school):
    school.report("lucia")
    assert school.report(None).status_code == 401


def test_the_teacher_does_not_receive_the_last_report(school):
    school.report("lucia")
    assert school.report("teacher").status_code == 404


def test_nothing_on_the_way_keeps_a_report(school):
    for _ in range(2):
        assert "no-store" in school.report("lucia").headers["cache-control"]
