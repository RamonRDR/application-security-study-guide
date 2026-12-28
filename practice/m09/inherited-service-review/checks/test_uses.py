DAY = {"day": "2026-10-05"}


def test_the_login_accepts_the_right_password_only(web, people):
    assert people["ines"].get("/members/me").json() == {"name": "ines", "company": "Serra", "role": "member", "phone": "555-0101"}
    assert web().post("/login", json={"name": "ines", "password": "wrong"}).status_code == 401
    assert web().get("/members/me").status_code == 401


def test_a_member_changes_the_own_phone(people):
    assert people["ines"].patch("/members/me", json={"phone": "555-0199"}).status_code == 204
    assert people["ines"].get("/members/me").json()["phone"] == "555-0199"
    assert people["tomas"].get("/members/me").json()["phone"] == "555-0102"


def test_the_manager_sees_the_members_and_every_invoice(people):
    rita = people["rita"]
    assert [member["name"] for member in rita.get("/members").json()] == ["ines", "rita", "tomas"]
    assert [invoice["id"] for invoice in rita.get("/invoices").json()] == [1, 2, 3]
    assert rita.get("/invoices/2").json()["amount"] == 34000


def test_a_company_reads_the_own_invoices(people):
    assert [invoice["id"] for invoice in people["ines"].get("/invoices").json()] == [1, 3]
    assert people["ines"].get("/invoices/3").json()["amount"] == 15500


def test_the_calendar_still_says_who_has_each_hour(people):
    shown = people["ines"].get("/rooms/1/calendar", params=DAY).json()
    assert [(entry["id"], entry["hour"], entry["by"], entry["company"]) for entry in shown] == [(1, 9, "ines", "Serra"), (2, 10, "tomas", "Vale")]


def test_a_member_books_moves_and_cancels(people):
    ines = people["ines"]
    booked = ines.post("/bookings", json={"room": 2, "hour": 11, **DAY})
    assert booked.status_code == 201
    assert ines.get("/bookings").json()[-1]["door_code"] == booked.json()["door_code"]
    path = "/bookings/%d" % booked.json()["id"]
    assert (ines.patch(path, json={"hour": 12}).status_code, ines.delete(path).status_code) == (204, 204)
    assert ines.patch("/bookings/1", json={"hour": 10}).status_code == 409


def test_the_manager_moves_and_cancels_for_a_member(people):
    rita = people["rita"]
    assert rita.patch("/bookings/2", json={"hour": 16}).status_code == 204
    assert people["tomas"].get("/bookings").json()[0]["hour"] == 16
    assert rita.delete("/bookings/2").status_code == 204


def test_the_public_site_reads_the_rooms_without_a_login(web):
    assert [room["name"] for room in web().get("/rooms").json()] == ["Attic", "Corner", "Garden"]
    answer = web().get("/rooms", params={"sort": "seats"})
    assert [room["name"] for room in answer.json()] == ["Attic", "Garden", "Corner"]
    assert web(If_None_Match=answer.headers["etag"]).get("/rooms", params={"sort": "seats"}).status_code == 304
    assert web().get("/rooms/suggestion").json()["name"] in ("Attic", "Corner", "Garden")
