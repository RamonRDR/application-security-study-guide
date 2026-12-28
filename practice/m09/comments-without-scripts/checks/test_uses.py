import json

import pytest

TYPED = ["Ação às 7h, é ótimo! ¿Mañana?", "I <3 this & \"that\", it's 5 > 4", "&lt;b&gt; is how one writes <b>", "javascript: is only a word here"]


@pytest.mark.parametrize("text", TYPED)
def test_the_reader_sees_what_was_typed(page, send, text):
    assert send(text=text) == 303
    assert page().all("p", "text")[-1][2] == text


@pytest.mark.parametrize("author", ["João d'Ávila", "\"Teo\" & Iara", "I <3 trails"])
def test_the_name_is_complete_in_the_attribute(page, send, author):
    assert send(author=author) == 303
    assert page().all("article", "comment")[-1][1]["data-author"] == author


@pytest.mark.parametrize("link", ["https://photos.example/lake?a=1&b=2#top", "http://127.0.0.1:8010/", "HTTPS://photos.example/"])
def test_a_link_of_the_web_works(page, send, link):
    assert send(link=link) == 303
    assert page().all("a", "link")[-1][1]["href"] == link


def test_a_comment_without_a_link_shows_none(page, send):
    before = len(page().all("a", "link"))
    assert send() == 303
    assert len(page().all("a", "link")) == before


@pytest.mark.parametrize("text", TYPED)
def test_the_script_receives_the_comments_in_order(page, send, text):
    assert send(text=text) == 303
    found = page()
    data, = (json.loads(element[2]) for element in found.elements if element[1].get("id") == "comments-data")
    assert [comment["text"] for comment in data] == [element[2] for element in found.all("p", "text")]
    assert (data[-1]["author"], data[-1]["text"]) == ("Lia", text)


def test_the_files_of_the_page_are_delivered(client, page):
    for script in page().all("script"):
        if "src" in script[1]:
            answer = client.get(script[1]["src"])
            assert answer.status_code == 200 and "javascript" in answer.headers["content-type"]
