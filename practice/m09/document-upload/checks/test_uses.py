from urllib.parse import unquote

import pytest


@pytest.mark.parametrize("name, kind, first", [
    ("invoice.pdf", "application/pdf", "pdf"), ("photo.PNG", "image/png", "png"), ("photo.jpg", "image/jpeg", "jpeg"), ("photo.jpeg", "image/jpeg", "jpeg")])
def test_each_kind_arrives_and_returns_equal(office, content, name, kind, first):
    number = office.send(name, content[first]).json()["id"]
    assert office.web().get("/documents").json() == [{"id": number, "name": name, "type": kind, "size": len(content[first])}]
    answer = office.web().get("/documents/%d" % number)
    assert (answer.content, answer.headers["content-type"]) == (content[first], kind)


@pytest.mark.parametrize("name", ["recibo de março.pdf", "l'été \"2026\".pdf", "año; nuevo.pdf"])
def test_the_name_returns_as_it_was_typed(office, name):
    number = office.send(name).json()["id"]
    assert office.web().get("/documents").json()[0]["name"] == name
    shown = office.web().get("/documents/%d" % number).headers["content-disposition"]
    assert name in unquote(shown)


def test_two_documents_may_have_the_same_name(office, content):
    first, second = office.send().json()["id"], office.send(content=content["pdf"] + b" 2").json()["id"]
    assert office.web().get("/documents/%d" % first).content == content["pdf"]
    assert office.web().get("/documents/%d" % second).content == content["pdf"] + b" 2"


def test_a_document_of_the_largest_size_is_accepted_in_small_pieces(office, content):
    pieces = [bytes([byte]) for byte in content["pdf"].ljust(1000)]
    assert office.run(pieces)[0] == 201
    assert office.web().get("/documents").json()[0]["size"] == 1000


def test_a_deleted_document_gives_its_space_back(office, content):
    large = content["pdf"].ljust(1000)
    first = office.send(content=large).json()["id"]
    assert [office.send(content=large).status_code for _ in range(2)] == [201, 409]
    assert office.web().delete("/documents/%d" % first).status_code == 204
    assert len(office.files()) == 1
    assert office.send(content=large).status_code == 201


def test_each_person_has_an_own_list_and_an_own_limit(office):
    numbers = [office.send().json()["id"] for _ in range(4)]
    assert office.send(person="tomas").status_code == 201
    tomas = office.web("tomas")
    assert len(tomas.get("/documents").json()) == 1
    assert [tomas.get("/documents/%d" % numbers[0]).status_code, tomas.delete("/documents/%d" % numbers[0]).status_code] == [404, 404]
    assert office.web("nobody").get("/documents").status_code == 401
