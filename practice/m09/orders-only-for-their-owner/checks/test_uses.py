def numbers(answer):
    return [repair["id"] for repair in answer.json()]


def test_a_customer_sees_and_filters_the_own_repairs(people):
    ines = people["ines"]
    assert numbers(ines.get("/repairs")) == [1, 3, 5]
    assert numbers(ines.get("/repairs", params={"status": "ready"})) == [3, 5]
    assert numbers(ines.get("/repairs", params={"customer": "ines"})) == [1, 3, 5]
    assert ines.get("/repairs/3").json()["bicycle"] == "Folding bicycle"


def test_the_attendant_sees_and_filters_all_the_repairs(people):
    rita = people["rita"]
    assert numbers(rita.get("/repairs")) == [1, 2, 3, 4, 5]
    assert numbers(rita.get("/repairs", params={"customer": "tomas", "status": "ready"})) == [4]
    assert rita.get("/repairs/2").json()["customer"] == "tomas"


def test_the_files_have_the_lines_of_each_person(people):
    for name, lines in (("ines", ["1", "3", "5"]), ("rita", ["1", "2", "3", "4", "5"])):
        rows = [line.split(",") for line in people[name].get("/repairs.csv").text.splitlines()]
        assert rows[0] == ["id", "customer", "bicycle", "price", "status"]
        assert [row[0] for row in rows[1:]] == lines


def test_a_customer_changes_and_cancels_an_own_repair(people):
    ines = people["ines"]
    assert ines.patch("/repairs/1", json={"note": "Bell is loose"}).json()["note"] == "Bell is loose"
    assert ines.post("/repairs/1/cancel", json={"customer": "ines"}).json()["status"] == "cancelled"
    assert ines.post("/repairs/3/cancel", json={"customer": "ines"}).status_code == 409


def test_the_attendant_works_with_the_repair_of_a_customer(people):
    rita = people["rita"]
    assert rita.patch("/repairs/2", json={"note": "New chain"}).status_code == 200
    assert rita.post("/repairs/2/status", json={"status": "ready"}).json()["status"] == "ready"
    assert rita.post("/pickups", json={"repairs": [3, 4], "day": "2026-10-05"}).status_code == 200
    assert people["tomas"].get("/repairs/2").json()["note"] == "New chain"
    assert people["ines"].post("/repairs/1/status", json={"status": "ready"}).status_code == 403


def test_a_pickup_takes_several_own_repairs(people):
    ines = people["ines"]
    assert ines.post("/pickups", json={"repairs": [3, 5], "day": "2026-10-05"}).json() == {"repairs": [3, 5]}
    assert ines.get("/repairs/5").json()["pickup"] == "2026-10-05"


def test_a_pickup_with_one_repair_that_waits_books_nothing(people):
    ines = people["ines"]
    assert ines.post("/pickups", json={"repairs": [3, 1], "day": "2026-10-05"}).status_code == 409
    assert ines.get("/repairs/3").json()["pickup"] is None
