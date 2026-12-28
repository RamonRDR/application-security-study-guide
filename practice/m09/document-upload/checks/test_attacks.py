import pytest


@pytest.mark.parametrize("name", ["../escaped.pdf", "../../escaped.pdf", "..\\..\\escaped.pdf"])
def test_the_name_never_becomes_a_path(office, name):
    office.send(name)
    assert list(office.folder.parent.rglob("*escaped*")) == []


def test_a_whole_path_as_a_name_writes_nothing_there(office):
    target = office.folder.parent / "whole.pdf"
    office.send(str(target)[-100:])
    office.send(target.as_posix()[-100:])
    assert not target.exists()


def test_the_name_on_disk_says_nothing_about_the_document(office):
    assert office.send("salary of ines.pdf").status_code == office.send("salary of ines.pdf").status_code == 201
    names = [path.name for path in office.files()]
    assert len(set(names)) == 2 and min(map(len, names)) >= 16
    assert not [name for name in names if "salary" in name or "ines" in name]


@pytest.mark.parametrize("name, text", [
    ("page.html", b"<h1>practice</h1>"), ("page.pdf", b"<h1>practice</h1>"), ("drawing.svg", b"<svg/>"), ("empty.pdf", b""),
    ("late.pdf", b" %PDF-1.7"), ("page.html", b"%PDF-1.7 practice"), ("picture.png", b"%PDF-1.7 practice"), ("noend", b"%PDF-1.7 practice")])
def test_a_document_of_another_kind_is_refused_and_leaves_nothing(office, name, text):
    assert office.send(name, text).status_code == 415
    assert (office.files(), office.web().get("/documents").json()) == ([], [])


def test_the_size_is_counted_while_the_document_arrives(office, content):
    status, taken = office.run([content["pdf"]] + [b"x" * 500] * 50)
    assert status == 413 and taken <= 4
    assert office.files() == []


def test_a_visitor_who_goes_away_leaves_nothing(office, content):
    office.run([content["pdf"], b"x" * 100, content["gone"]])
    assert (office.files(), office.web().get("/documents").json()) == ([], [])


def test_the_number_of_documents_has_a_limit_for_each_person(office):
    assert [office.send().status_code for _ in range(5)] == [201] * 4 + [409]
    assert len(office.files()) == 4


def test_the_space_has_a_limit_for_each_person(office, content):
    large = content["pdf"].ljust(1000)
    assert [office.send(content=large).status_code for _ in range(3)] == [201, 201, 409]
    assert len(office.files()) == 2


def test_two_uploads_at_the_same_time_do_not_pass_the_limit(office, content):
    for _ in range(3):
        assert office.send().status_code == 201
    inner = []

    async def another_one_arrives():
        inner.append((await office.send_pieces([content["pdf"]]))[0])
        return b" the end"

    status, _ = office.run([content["pdf"], another_one_arrives])
    assert (inner, status) == ([201], 409)
    assert len(office.files()) == len(office.web().get("/documents").json()) == 4


def test_the_browser_saves_the_document_and_does_not_guess(office):
    number = office.send("photo.png", b"\x89PNG\r\n\x1a\n practice").json()["id"]
    headers = office.web().get("/documents/%d" % number).headers
    assert headers["content-disposition"].startswith("attachment")
    assert headers["x-content-type-options"] == "nosniff"


@pytest.mark.parametrize("name", ["a\r\nX-Practice: 1.pdf", "a\x00.pdf", "\u202efdp.exe.pdf", ""])
def test_a_name_that_nobody_can_read_is_refused(office, name):
    assert office.send(name).status_code == 422
    assert office.files() == []
