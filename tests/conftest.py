import os

# Tests always use a fresh in-memory database, never the real one.
os.environ["DATABASE_URL"] = "sqlite://"

import pytest

from app import app
from models import Requirement, StepResult, TestCase, TestRun, TestStep, db


@pytest.fixture()
def client():
    app.config["TESTING"] = True
    with app.app_context():
        db.drop_all()
        db.create_all()
    return app.test_client()


@pytest.fixture()
def add_run():
    """Run the test case of requirement 1 with the given step results, e.g. ["passed", "failed"]."""

    def run(results):
        with app.app_context():
            req = db.session.get(Requirement, 1)
            if req.test_cases:
                tc = req.test_cases[0]
            else:
                tc = TestCase(project_id=1, title="Login test",
                              steps=[TestStep(position=i + 1, action=f"Step {i + 1}") for i in range(len(results))])
                tc.requirements.append(req)
                db.session.add(tc)
            tc.runs.append(TestRun(results=[StepResult(position=i + 1, result=r) for i, r in enumerate(results)]))
            db.session.commit()

    return run