import pytest

OUTSIDE = ["https://other-site.example/loans", "//other-site.example/loans", "///other-site.example", "/\\other-site.example",
           "\\\\other-site.example", "/\t/other-site.example", "https:other-site.example", "HTTPS://other-site.example",
           "https://127.0.0.1@other-site.example/", "http://127.0.0.1.other-site.example/loans"]


@pytest.mark.parametrize("address", OUTSIDE)
def test_the_login_does_not_leave_the_site(reader, host_after, address):
    assert host_after(reader.post("/login", data={"card": "4417", "next": address})) == "127.0.0.1"


@pytest.mark.parametrize("address", OUTSIDE)
def test_the_page_of_the_login_does_not_send_a_known_reader_outside(reader, host_after, address):
    reader.post("/login", data={"card": "4417"})
    assert host_after(reader.get("/login", params={"next": address})) == "127.0.0.1"


@pytest.mark.parametrize("address", ["https://other-site.example/loans", "//other-site.example/loans"])
def test_an_address_of_another_site_becomes_the_page_of_the_loans(reader, address):
    answer = reader.post("/login", data={"card": "4417", "next": address})
    assert answer.headers["location"] == "/loans"
    assert reader.get("/loans").status_code == 200
