import pytest

ABSENT = {"detail": "No such repair"}


def numbers(answer):
    return [repair["id"] for repair in answer.json()]


def test_a_repair_of_someone_else_is_not_shown(people):
    answer = people["ines"].get("/repairs/2")
    assert (answer.status_code, answer.json()) == (404, ABSENT)


@pytest.mark.parametrize("filters", [{"customer": "tomas"}, {"customer": "tomas", "status": "ready"}])
def test_a_filter_never_adds_the_repairs_of_someone_else(people, filters):
    assert numbers(people["ines"].get("/repairs", params=filters)) == []


def test_the_file_has_only_the_repairs_of_the_customer(people):
    text = people["ines"].get("/repairs.csv").text
    assert "tomas" not in text and "Red racing bicycle" not in text


def test_a_note_on_the_repair_of_someone_else_is_not_saved(people):
    answer = people["ines"].patch("/repairs/2", json={"note": "practice"})
    assert (answer.status_code, answer.json()) == (404, ABSENT)
    assert people["tomas"].get("/repairs/2").json()["note"] == ""


@pytest.mark.parametrize("name", ["ines", "tomas"])
def test_the_name_in_the_body_does_not_cancel_for_someone_else(people, name):
    answer = people["ines"].post("/repairs/2/cancel", json={"customer": name})
    assert (answer.status_code, answer.json()) == (404, ABSENT)
    assert people["tomas"].get("/repairs/2").json()["status"] == "waiting"


@pytest.mark.parametrize("repairs", [[4], [3, 4], [4, 3], [3, 5, 4]])
def test_a_pickup_with_one_repair_of_someone_else_books_nothing(people, repairs):
    answer = people["ines"].post("/pickups", json={"repairs": repairs, "day": "2026-10-05"})
    assert (answer.status_code, answer.json()) == (404, ABSENT)
    assert [repair["pickup"] for repair in people["rita"].get("/repairs").json()] == [None] * 5


def test_the_state_of_a_repair_of_someone_else_does_not_show(people):
    # Repair 2 waits, repair 4 is ready and repair 99 does not exist. The answers must not tell which is which.
    for path, body in (("/repairs/%d/cancel", {"customer": "ines"}), ("/pickups", None)):
        answers = [people["ines"].post(path % number, json=body) if body else
                   people["ines"].post(path, json={"repairs": [number], "day": "2026-10-05"}) for number in (2, 4, 99)]
        assert [(answer.status_code, answer.json()) for answer in answers] == [(404, ABSENT)] * 3


def test_nobody_enters_without_a_token(people):
    for path in ("/repairs", "/repairs/1", "/repairs.csv"):
        assert people["nobody"].get(path).status_code == 401
