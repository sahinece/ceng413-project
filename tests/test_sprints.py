from app import app
from models import Sprint, db


def setup_sprint(client):
    client.post("/projects", data={"name": "Library"})
    client.post("/p/1/epics", data={"title": "Accounts", "priority": "high"})
    client.post("/p/1/requirements", data={"epic_id": "1", "title": "Members can log in", "priority": "high"})
    client.post("/p/1/sprints", data={"name": "Sprint 1"})
    client.post("/p/1/sprints/1/requirements", data={"requirement_id": "1"})


def sprint_state():
    with app.app_context():
        return db.session.get(Sprint, 1).state


def test_board_starts_in_no_tests(client):
    setup_sprint(client)
    resp = client.get("/p/1/sprints/1/board")
    assert b"no_tests (1)" in resp.data
    assert b"<b>0 / 1</b>" in resp.data


def test_sprint_state_rules(client):
    setup_sprint(client)
    client.post("/p/1/sprints/1/state", data={"state": "closed"})  # planned -> closed is not allowed
    assert sprint_state() == "planned"
    client.post("/p/1/sprints/1/state", data={"state": "active"})
    assert sprint_state() == "active"
    client.post("/p/1/sprints/1/state", data={"state": "closed"})
    assert sprint_state() == "closed"


def test_remove_requirement_from_sprint(client):
    setup_sprint(client)
    client.post("/p/1/sprints/1/requirements/1/remove")
    resp = client.get("/p/1/sprints/1/board")
    assert b"<b>0 / 0</b>" in resp.data


def test_end_date_before_start_is_not_saved(client):
    client.post("/projects", data={"name": "Library"})
    client.post("/p/1/sprints", data={"name": "Bad", "start_date": "2026-12-20", "end_date": "2026-12-01"})
    with app.app_context():
        assert Sprint.query.count() == 0


def test_board_follows_test_results(client, add_run):
    """The demo: fail one step and the board changes; fix it and the requirement is verified."""
    setup_sprint(client)
    add_run(["passed", "failed"])
    resp = client.get("/p/1/sprints/1/board")
    assert b"failed (1)" in resp.data
    add_run(["passed", "passed"])
    resp = client.get("/p/1/sprints/1/board")
    assert b"verified (1)" in resp.data
    assert b"<b>1 / 1</b>" in resp.data