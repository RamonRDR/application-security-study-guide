import pytest


def test_the_list_shows_only_published_plants(names, count):
    assert len(names()) == count() == 7
    assert "Black dahlia" not in names()


@pytest.mark.parametrize("term, found", [
    ("thyme", "Thyme"), ("lion's", "Lion's tail"), ("select", "Select Red tomato"), ("union", "Union Jack rose")])
def test_common_words_and_apostrophes_are_found(names, count, term, found):
    assert (names(term=term), count(term=term)) == ([found], 1)


def test_a_category_with_an_apostrophe_works(names, count):
    assert names(category="Children's garden") == ["Label set A_1", "Organic compost 100%"]
    assert count(category="Children's garden") == 2


def test_the_term_and_the_category_work_together(names, count):
    assert names(term="rose", category="Flowers") == ["Union Jack rose"]
    assert count(term="rose", category="Flowers") == 1


def test_an_unknown_category_gives_an_empty_list(names, count):
    assert (names(category="Trees"), count(category="Trees")) == ([], 0)


def test_the_list_is_sorted_as_the_visitor_chose(names):
    assert names(sort="price")[:2] == ["Select Red tomato", "Thyme"]
    assert names(sort="price", direction="desc")[:2] == ["Union Jack rose", "Lion's tail"]
    assert names(sort="newest", direction="desc")[0] == "Label set A_1"
    assert names(sort="name", direction="asc") == names() == sorted(names())
