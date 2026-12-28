def test_the_calendar_is_calculated_once_for_everyone(school):
    for person in ("lucia", "pavel", None):
        assert school.ask("GET", "/calendar", person).json() == {"month": 1, "concert": "Day 11"}
    assert school.calculated == ["calendar"]


def test_the_browser_may_keep_the_calendar(school):
    for _ in range(2):
        assert school.ask("GET", "/calendar").headers["cache-control"] == "public, max-age=60"


def test_each_month_has_its_own_page(school):
    assert school.ask("GET", "/calendar", params={"month": 2}).json()["month"] == 2
    assert school.ask("GET", "/calendar", params={"month": 3}).json()["month"] == 3


def test_a_report_is_calculated_once_for_each_student_and_term(school):
    for _ in range(2):
        for student in ("lucia", "pavel"):
            for term in (1, 2):
                assert school.report(student, term).json()["term"] == term
    assert school.calculated == ["report"] * 4


def test_a_new_mark_appears_in_the_report(school):
    assert school.report("lucia").json()["marks"] == [9]
    school.mark("lucia", 7)
    assert school.report("lucia").json()["marks"] == [9, 7]


def test_a_new_mark_does_not_calculate_the_report_of_another_student(school):
    school.report("lucia")
    school.report("pavel")
    school.mark("lucia", 7)
    school.report("pavel")
    assert school.calculated == ["report"] * 2


def test_only_the_teacher_writes_marks(school):
    assert school.mark("pavel", 10, person="pavel").status_code == 403
