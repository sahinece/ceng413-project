from app import app
from models import Requirement


def setup_project(client):
    client.post("/projects", data={"name": "Library"})
    client.post("/p/1/epics", data={"title": "Accounts", "priority": "high"})


def add_requirement(client, title="Members can log in", priority="high"):
    return client.post(
        "/p/1/requirements",
        data={"epic_id": "1", "title": title, "priority": priority,
              "acceptance_criteria": "Wrong password shows an error"},
        follow_redirects=True,
    )


def test_create_requirement(client):
    setup_project(client)
    resp = add_requirement(client)
    assert b"REQ-1" in resp.data
    assert b"no_tests" in resp.data


def test_requirement_needs_epic_of_same_project(client):
    setup_project(client)
    client.post("/projects", data={"name": "Other"})
    client.post("/p/2/requirements", data={"epic_id": "1", "title": "Hack", "priority": "high"})
    with app.app_context():
        assert Requirement.query.count() == 0


def test_filter_by_priority(client):
    setup_project(client)
    add_requirement(client, "Login", "high")
    add_requirement(client, "Logout", "low")
    resp = client.get("/p/1/requirements?priority=low")
    assert b">Logout</a>" in resp.data
    assert b">Login</a>" not in resp.data


def test_edit_requirement(client):
    setup_project(client)
    add_requirement(client)
    resp = client.post(
        "/p/1/requirements/1/edit",
        data={"epic_id": "1", "title": "New title", "priority": "low"},
        follow_redirects=True,
    )
    assert b"New title" in resp.data
    assert b"Priority: <b>low</b>" in resp.data


def test_delete_requirement(client):
    setup_project(client)
    add_requirement(client)
    client.post("/p/1/requirements/1/delete")
    assert client.get("/p/1/requirements/1").status_code == 404


def test_requirement_of_other_project_is_404(client):
    setup_project(client)
    add_requirement(client)
    client.post("/projects", data={"name": "Other"})
    assert client.get("/p/2/requirements/1").status_code == 404


def test_failed_test_makes_requirement_failed(client, add_run):
    setup_project(client)
    add_requirement(client)
    add_run(["passed", "failed"])
    resp = client.get("/p/1/requirements/1")
    assert b"Status: <b>failed</b>" in resp.data
    assert b"Login test" in resp.data