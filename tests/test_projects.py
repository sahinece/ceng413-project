from app import app
from models import Epic, Project


def test_healthz_and_readyz(client):
    assert client.get("/healthz").data == b"ok"
    assert client.get("/readyz").status_code == 200


def test_create_project_shows_in_list(client):
    resp = client.post("/projects", data={"name": "Library", "description": "Books"}, follow_redirects=True)
    assert b"Library" in resp.data


def test_empty_project_name_is_not_saved(client):
    client.post("/projects", data={"name": "   "})
    with app.app_context():
        assert Project.query.count() == 0


def test_edit_and_archive_project(client):
    client.post("/projects", data={"name": "Library"})
    client.post("/p/1/edit", data={"name": "Library v2", "description": "x"})
    resp = client.post("/p/1/archive", follow_redirects=True)
    assert b"Library v2 (archived)" in resp.data
    resp = client.post("/p/1/archive", follow_redirects=True)
    assert b"(archived)" not in resp.data


def test_epic_with_bad_priority_is_not_saved(client):
    client.post("/projects", data={"name": "Library"})
    client.post("/p/1/epics", data={"title": "Accounts", "priority": "urgent"})
    client.post("/p/1/epics", data={"title": "Loans", "priority": "high"})
    with app.app_context():
        assert [e.title for e in Epic.query.all()] == ["Loans"]


def test_unknown_project_is_404(client):
    assert client.get("/p/99").status_code == 404