import os

os.environ["DATABASE_URL"] = "sqlite://"

import pytest  # noqa: E402

from app import app  # noqa: E402
from models import TestCase, db  # noqa: E402


@pytest.fixture()
def client():
    assert app.config["SQLALCHEMY_DATABASE_URI"] == "sqlite://"
    app.config["TESTING"] = True
    with app.app_context():
        db.drop_all()
        db.create_all()
    return app.test_client()


def create_testcase(client):
    client.post("/projects", data={"name": "Demo"})
    return client.post(
        "/p/1/tests",
        data={
            "title": "Login works",
            "action": ["Open login page", "Enter password"],
            "expected": ["Form shown", "Logged in"],
        },
        follow_redirects=True,
    )


def test_create_testcase_shows_steps(client):
    resp = create_testcase(client)
    assert resp.status_code == 200
    assert b"Login works" in resp.data
    assert b"Open login page" in resp.data
    assert b"Status: not run" in resp.data


def test_empty_title_is_not_saved(client):
    client.post("/projects", data={"name": "Demo"})
    client.post("/p/1/tests", data={"title": "", "action": ["x"], "expected": ["y"]})
    with app.app_context():
        assert TestCase.query.count() == 0


def test_failed_step_makes_test_failed(client):
    create_testcase(client)
    resp = client.post(
        "/p/1/tests/1/run",
        data={"result_1": "passed", "result_2": "failed"},
        follow_redirects=True,
    )
    assert b"Status: failed" in resp.data


def test_all_passed_steps_make_test_passed(client):
    create_testcase(client)
    resp = client.post(
        "/p/1/tests/1/run",
        data={"result_1": "passed", "result_2": "passed"},
        follow_redirects=True,
    )
    assert b"Status: passed" in resp.data


def test_edit_reorders_steps(client):
    create_testcase(client)
    resp = client.post(
        "/p/1/tests/1/edit",
        data={
            "title": "Login works",
            "order": ["2", "1"],
            "action": ["Open login page", "Enter password"],
            "expected": ["Form shown", "Logged in"],
        },
        follow_redirects=True,
    )
    assert resp.data.index(b"Enter password") < resp.data.index(b"Open login page")


def test_copy_testcase(client):
    create_testcase(client)
    resp = client.post("/p/1/tests/1/copy", follow_redirects=True)
    assert b"Copy of Login works" in resp.data
    assert b"Open login page" in resp.data


def test_testcase_of_other_project_is_404(client):
    create_testcase(client)
    client.post("/projects", data={"name": "Other"})
    assert client.get("/p/2/tests/1").status_code == 404