def facts(gym, *names):
    line = gym.last()
    return tuple(line.get(name) for name in names)


def test_each_request_has_one_line_with_its_facts(gym):
    gym.login()
    assert facts(gym, "method", "route", "status", "person") == ("POST", "/login", 200, None)
    gym.enter()
    gym.client.get("/classes")
    assert facts(gym, "method", "route", "status", "person") == ("GET", "/classes", 200, "nadia")
    assert len(gym.text().splitlines()) == 3


def test_refusals_are_in_the_diary(gym):
    gym.login("a wrong password")
    assert facts(gym, "route", "status") == ("/login", 401)
    gym.client.get("/classes")
    assert facts(gym, "route", "status", "person") == ("/classes", 401, None)
    gym.client.post("/invitations/none", json={"password": "rowing on a grey lake"})
    assert facts(gym, "route", "status") == ("/invitations/{code}", 404)


def test_an_address_that_does_not_exist_has_no_route(gym):
    gym.client.get("/nothing-here")
    assert facts(gym, "route", "status") == (None, 404)


def test_the_size_of_the_body_is_counted_in_bytes(gym):
    gym.client.post("/login", content='{"name": "zoë"}'.encode(), headers={"content-type": "application/json"})
    assert facts(gym, "status", "size") == (422, 16)


def test_the_diary_says_which_field_was_wrong(gym):
    gym.client.post("/login", json={"name": "nadia"})
    assert facts(gym, "status", "problems") == (422, ["body.password"])


def test_the_service_still_answers(gym):
    gym.enter()
    link = gym.client.post("/invitations", params={"name": "omar"}).json()["link"]
    assert gym.client.post(link, json={"password": "rowing on a grey lake"}).json() == {"name": "omar"}
    assert gym.client.get("/classes").json() == {"day": "monday", "class": "Rowing", "member": "nadia"}
