def test_the_diary_has_no_password(gym):
    gym.login()
    gym.login("a towel and two weight")
    assert "towel" not in gym.text()


def test_the_diary_has_no_token(gym):
    token = gym.enter()
    gym.client.get("/classes")
    assert token not in gym.text()


def test_the_diary_has_no_code_of_an_invitation(gym):
    gym.enter()
    link = gym.client.post("/invitations", params={"name": "omar"}).json()["link"]
    assert gym.client.post(link, json={"password": "short"}).status_code == 422
    assert gym.client.post(link, json={"password": "rowing on a grey lake"}).status_code == 200
    assert link.rsplit("/", 1)[1] not in gym.text()


def test_the_diary_has_no_password_that_was_refused_by_the_form(gym):
    gym.enter()
    link = gym.client.post("/invitations", params={"name": "omar"}).json()["link"]
    assert gym.client.post(link, json={"password": "tooshort"}).status_code == 422
    assert gym.client.post("/login", json={"name": "nadia", "password": "heavy" * 20}).status_code == 422
    assert "tooshort" not in gym.text() and "heavy" not in gym.text()


def test_the_diary_has_no_value_of_the_query(gym):
    gym.enter()
    gym.client.get("/classes", params={"day": "my-secret-day"})
    assert "my-secret-day" not in gym.text()
