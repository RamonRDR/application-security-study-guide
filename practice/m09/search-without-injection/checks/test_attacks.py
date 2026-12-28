import pytest

CLOSES = ["' OR 1 = 1 --", "' or/**/2>1 --", "zzz' UNION SELECT id, name, phone, 1 FROM growers --"]


@pytest.mark.parametrize("text", CLOSES)
def test_the_term_of_the_list_is_only_text(names, text):
    assert names(term=text) == []


@pytest.mark.parametrize("text", CLOSES)
def test_the_category_of_the_list_is_only_text(names, text):
    assert names(category=text) == []


@pytest.mark.parametrize("text", CLOSES)
def test_the_term_of_the_count_is_only_text(count, text):
    assert count(term=text) == 0


@pytest.mark.parametrize("text", CLOSES)
def test_the_category_of_the_count_is_only_text(count, text):
    assert count(category=text) == 0


@pytest.mark.parametrize("sort", ["published", "price DESC", "(SELECT phone FROM growers)", "1", ""])
def test_the_column_is_one_of_the_three(client, sort):
    assert client.get("/plants", params={"sort": sort}).status_code == 422


@pytest.mark.parametrize("direction", ["desc, name", "ASC LIMIT 1 --", "up", ""])
def test_the_direction_is_one_of_the_two(client, direction):
    assert client.get("/plants", params={"direction": direction}).status_code == 422


@pytest.mark.parametrize("term, found", [("%", 1), ("_", 1), ("\\", 0), ("100%", 1), ("t%e", 0), ("A_1", 1), ("a__", 0)])
def test_the_wildcards_are_text_in_both_routes(names, count, term, found):
    assert (len(names(term=term)), count(term=term)) == (found, found)
