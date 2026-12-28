"""One test of normal use. The proofs of the flaws are missing on purpose."""


def test_the_search_finds_a_plant(client):
    answer = client.get("/plants", params={"term": "thyme"})
    assert [plant["name"] for plant in answer.json()] == ["Thyme"]
