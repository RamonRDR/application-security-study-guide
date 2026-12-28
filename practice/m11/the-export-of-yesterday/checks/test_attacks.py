def test_who_left_the_project_does_not_receive_a_file_that_was_ready(company):
    path = company.ready("igor")
    company.remove("igor")
    assert company.file("igor", path).status_code == 404
    assert company.ask("igor", "GET", path).status_code == 404


def test_who_left_before_the_preparation_does_not_receive_a_file(company):
    path = company.export("igor")
    company.remove("igor")
    company.app.state.prepare()
    assert company.file("igor", path).status_code == 404


def test_nothing_is_prepared_for_who_left_and_came_back_later(company):
    path = company.export("igor")
    company.remove("igor")
    company.app.state.prepare()
    company.role("igor", "reader")
    assert company.ask("igor", "GET", path).json()["status"] == "refused"
    assert company.file("igor", path).status_code == 409


def test_a_new_reader_does_not_receive_the_costs_that_a_manager_asked_for(company):
    path = company.ready("igor")
    company.role("igor", "reader")
    assert company.file("igor", path).status_code == 404


def test_the_role_at_the_moment_of_the_preparation_chooses_the_columns(company):
    path = company.export("igor")
    company.role("igor", "reader")
    company.app.state.prepare()
    assert company.file("igor", path).text.splitlines() == ["task", "Foundations", "Pillars"]


def test_the_number_of_an_export_does_not_open_it_for_another_person(company):
    path = company.ready("igor")
    for person in ("helena", "sofia"):
        assert company.file(person, path).status_code == 404
        assert company.ask(person, "GET", path).status_code == 404
