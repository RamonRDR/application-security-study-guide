import json
from collections import Counter

import pytest

TAG = "<img src=x onerror=\"document.title='practice'\">"
CLOSES = "</script><script>document.title='practice'</script>"
SPACE = "Lia onclick=document.title=1"
QUOTE = 'Lia" onclick="document.title=1'


def elements(page):
    """How many times each element appears, with the names of its attributes."""
    return Counter((tag, tuple(sorted(attributes))) for tag, attributes, _ in page.elements)


@pytest.fixture
def adds_the_same(page, send):
    """Compare what a plain comment adds to the page with what this one adds. Both must be equal."""
    def compare(**comment):
        first = elements(page())
        assert send() == 303
        second = elements(page())
        assert send(**comment) == 303
        return elements(page()) - second == second - first

    return compare


@pytest.mark.parametrize("text", [TAG, CLOSES, "<b>bold</b>", "<!-- "])
def test_the_text_of_a_comment_adds_no_element(adds_the_same, text):
    assert adds_the_same(text=text)


@pytest.mark.parametrize("author", [SPACE, QUOTE, "<i>Lia</i>", "Lia>"])
def test_the_name_of_the_author_adds_no_attribute_and_no_element(adds_the_same, author):
    assert adds_the_same(author=author)


@pytest.mark.parametrize("link", [
    "javascript:document.title='practice'", "JavaScript:document.title='practice'", " javascript:document.title='practice'",
    "java\tscript:document.title='practice'", "data:text/html,practice", "vbscript:practice", "//other.example/x", "trail", "http:", "https://"])
def test_a_link_that_is_not_of_the_web_is_refused(send, link):
    assert send(link=link) == 422


def test_an_old_comment_keeps_its_text_and_loses_its_bad_link(page):
    found = page()
    assert [link[1]["href"] for link in found.all("a", "link")] == ["https://trails.example/map?from=gate&to=lake"]
    assert "My photos of the lake" in [text[2] for text in found.all("p", "text")]


def test_the_page_has_no_script_and_no_handler_of_its_own(page):
    found = page()
    scripts = [element[1] for element in found.all("script") if element[1].get("type") != "application/json"]
    assert scripts and all(script.get("src", "").startswith("/static/") for script in scripts)
    assert not [name for _, attributes, _ in found.elements for name in attributes if name.startswith("on")]


@pytest.mark.parametrize("path", ["/", "/comments", "/nothing-here"])
def test_every_answer_has_a_policy_without_inline_scripts(client, path):
    policy = client.get(path).headers.get("content-security-policy", "")
    rules = {words[0].lower(): words[1:] for part in policy.split(";") if (words := part.split())}
    assert rules.get("default-src") == ["'none'"]
    assert rules.get("script-src") == rules.get("form-action") == ["'self'"]
    assert rules.get("base-uri") == ["'none'"]


def test_the_data_for_the_script_stay_data(page, send):
    assert send(text=CLOSES) == 303
    data, = (element[2] for element in page().elements if element[1].get("id") == "comments-data")
    assert json.loads(data)[-1]["text"] == CLOSES
