def test_common_texts_are_not_changed(office):
    office.enroll("Zoë O'Neill", "555 0101", "Mornings = best, 2 + 2 days")
    assert office.rows() == [["Zoë O'Neill", "555 0101", "Mornings = best, 2 + 2 days", "0"]]


def test_a_negative_number_is_still_a_number(office):
    office.enroll(hours=-2)
    assert office.rows()[0][3] == "-2"


def test_an_international_phone_is_accepted_and_can_be_read(office):
    office.enroll(phone="+44 20 7946 0100")
    assert office.rows()[0][1] == "'+44 20 7946 0100"


def test_the_service_keeps_what_the_person_typed(office):
    office.enroll(name="=Lena", phone="+44 20 7946 0100", note="-")
    assert office.client.get("/volunteers").json() == [{"name": "=Lena", "phone": "+44 20 7946 0100", "note": "-", "hours": 0}]


def test_the_file_has_titles_and_one_line_for_each_person(office):
    office.enroll()
    office.enroll("Ivo")
    answer = office.client.get("/volunteers.csv")
    assert answer.text.splitlines()[0] == "name,phone,note,hours"
    assert [row[0] for row in office.rows()] == ["Lena", "Ivo"]
    assert answer.headers["content-type"].startswith("text/csv") and "attachment" in answer.headers["content-disposition"]
