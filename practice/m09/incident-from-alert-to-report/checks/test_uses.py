def test_a_household_changes_between_its_profiles(club):
    bia = club.session("s01")
    assert bia.get("/me").json()["name"] == "teo"
    for member, name in ((1, "bia"), (2, "teo"), (1, "bia")):
        assert bia.post("/session/switch", json={"member": member}).json() == {"name": name}
        assert bia.get("/me").json()["name"] == name


def test_a_member_without_a_household_keeps_the_own_profile(club):
    ines = club.session("s02")
    assert ines.post("/session/switch", json={"member": 7}).json() == {"name": "ines"}


def test_points_and_keys_still_work(club):
    dora = club.session("s09")
    assert dora.post("/points", json={"to": "ines", "points": 300}).status_code == 204
    assert (dora.get("/me").json()["points"], club.session("s02").get("/me").json()["points"]) == (2000, 780)
    assert club.key("k1").post("/points", json={"to": "lia", "points": 30}).status_code == 204
    assert dora.post("/keys", json={"label": "New till"}).status_code == 201
    assert club.key("k1").post("/session/switch", json={"member": 9}).status_code == 403


def test_the_containment_leaves_the_others_inside(club):
    before = club.open()
    assert club.contain("raul") == 0
    assert club.open() == [name for name in before if name not in ("s03", "s06")]


def test_the_containment_deletes_nothing(club):
    before = {table: club.rows(table) for table in ("sessions", "keys", "movements", "members")}
    assert club.contain("otto", "mauro") == 0
    for table, rows in before.items():
        after = club.rows(table)
        assert [{**row, "ended": None} for row in after] == [{**row, "ended": None} for row in rows]
        # What had already ended keeps its first hour.
        assert all(new.get("ended") == old["ended"] for new, old in zip(after, rows) if old.get("ended"))


def test_an_unknown_name_changes_nothing(club, capsys):
    before = club.open()
    assert club.contain("dora", "nobody") == 2
    assert "nobody" in capsys.readouterr().out
    assert club.open() == before


def test_the_containment_can_run_twice(club, capsys):
    assert (club.contain("otto"), club.contain("otto")) == (0, 0)
    assert capsys.readouterr().out.splitlines() == ["0 session(s) and 2 key(s) ended.", "0 session(s) and 0 key(s) ended."]


def test_the_containment_is_in_the_log(club):
    club.contain("raul", "dora")
    assert {(event["event"], event["member"]) for event in club.events()} == {("contained", "raul"), ("contained", "dora")}
