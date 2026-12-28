import pytest


@pytest.mark.parametrize("address", ["/books/12", "/loans?order=title&page=2", "/books/12?from=https://example.org/list", "/books/12#notes"])
def test_the_reader_goes_back_to_the_page_that_they_wanted(reader, address):
    assert reader.post("/login", data={"card": "4417", "next": address}).headers["location"] == address
    assert reader.get("/login", params={"next": address}).headers["location"] == address


def test_the_whole_way_from_a_book_to_the_login_and_back(reader):
    login = reader.get("/books/12").headers["location"]
    assert login == "/login?next=/books/12"
    assert 'value="/books/12"' in reader.get(login).text
    assert "Book 12" in reader.get(reader.post("/login", data={"card": "4417", "next": "/books/12"}).headers["location"]).text


def test_without_an_address_the_login_opens_the_loans(reader):
    assert reader.post("/login", data={"card": "4417"}).headers["location"] == "/loans"


def test_an_unknown_card_does_not_enter(reader):
    assert reader.post("/login", data={"card": "9999", "next": "/loans"}).status_code == 401
    assert reader.get("/loans").status_code == 303
