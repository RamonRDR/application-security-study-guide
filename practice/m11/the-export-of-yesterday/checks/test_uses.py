def test_a_manager_receives_the_costs(company):
    answer = company.file("igor", company.ready("igor"))
    assert answer.text.splitlines() == ["task,cost", "Foundations,90000", "Pillars,140000"]
    assert "attachment" in answer.headers["content-disposition"]


def test_a_reader_receives_the_tasks_without_the_costs(company):
    assert company.file("sofia", company.ready("sofia")).text.splitlines() == ["task", "Foundations", "Pillars"]


def test_a_reader_who_became_a_manager_still_receives_the_file(company):
    path = company.ready("sofia")
    company.role("sofia", "manager")
    assert company.file("sofia", path).text.splitlines()[0] == "task"


def test_the_status_before_and_after_the_preparation(company):
    path = company.export("igor")
    assert company.ask("igor", "GET", path).json() == {"project": "bridge", "status": "waiting"}
    assert company.file("igor", path).status_code == 409
    company.app.state.prepare()
    assert company.ask("igor", "GET", path).json() == {"project": "bridge", "status": "ready"}


def test_one_refused_export_does_not_stop_the_others(company):
    company.export("igor")
    company.remove("igor")
    path = company.ready("sofia")
    assert company.file("sofia", path).status_code == 200


def test_a_project_of_other_people_has_no_export(company):
    assert company.ask("igor", "POST", "/projects/school/exports").status_code == 404
