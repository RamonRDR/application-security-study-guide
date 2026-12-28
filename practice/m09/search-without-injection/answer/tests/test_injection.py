"""Each test sends a text that would change the query, to each place that receives one."""
import pytest

ROUTES = ["/plants", "/plants/count"]
QUOTE = "' OR 1 = 1 --"


def found(client, route, **choices):
    answer = client.get(route, params=choices)
    assert answer.status_code == 200
    return answer.json()["count"] if route.endswith("count") else len(answer.json())


@pytest.mark.parametrize("route", ROUTES)
@pytest.mark.parametrize("field", ["term", "category"])
def test_a_quote_does_not_end_the_text(client, route, field):
    assert found(client, route, **{field: QUOTE}) == 0


@pytest.mark.parametrize("route", ROUTES)
def test_the_wildcards_are_text(client, route):
    assert found(client, route, term="t%e") == 0
    assert found(client, route, term="100%") == 1


@pytest.mark.parametrize("choice", [{"sort": "published"}, {"direction": "desc, id"}])
def test_the_order_is_chosen_from_a_list(client, choice):
    assert client.get("/plants", params=choice).status_code == 422


@pytest.mark.parametrize("route", ROUTES)
def test_an_honest_apostrophe_is_found(client, route):
    assert found(client, route, term="Lion's") == 1
    assert found(client, route, category="Children's garden") == 2
