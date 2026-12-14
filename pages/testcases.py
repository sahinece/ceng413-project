from flask import Blueprint, abort, redirect, render_template, request, url_for

from models import Project, Requirement, TestCase, TestStep, db
from status import latest_test_status

bp = Blueprint("testcases", __name__)


def get_testcase(pid, tid):
    tc = db.get_or_404(TestCase, tid)
    if tc.project_id != pid:
        abort(404)
    return tc


@bp.get("/p/<int:pid>/tests")
def list_testcases(pid):
    project = db.get_or_404(Project, pid)
    testcases = TestCase.query.filter_by(project_id=pid).order_by(TestCase.id).all()
    return render_template(
        "testcases/list.html", project=project, testcases=testcases, status_of=latest_test_status
    )


@bp.get("/p/<int:pid>/tests/new")
def new_testcase(pid):
    project = db.get_or_404(Project, pid)
    requirements = Requirement.query.filter_by(project_id=pid).order_by(Requirement.id).all()
    return render_template(
        "testcases/new.html", project=project, requirements=requirements, step_rows=range(1, 6)
    )


@bp.post("/p/<int:pid>/tests")
def create_testcase(pid):
    db.get_or_404(Project, pid)
    title = request.form.get("title", "").strip()
    if not title:
        return redirect(url_for("testcases.new_testcase", pid=pid))

    tc = TestCase(project_id=pid, title=title, description=request.form.get("description", "").strip())

    actions = request.form.getlist("action")
    expecteds = request.form.getlist("expected")
    position = 1
    for action, expected in zip(actions, expecteds):
        if action.strip():
            tc.steps.append(TestStep(position=position, action=action.strip(), expected=expected.strip()))
            position += 1

    req_ids = request.form.getlist("requirement_ids", type=int)
    tc.requirements = Requirement.query.filter(
        Requirement.project_id == pid, Requirement.id.in_(req_ids)
    ).all()

    db.session.add(tc)
    db.session.commit()
    return redirect(url_for("testcases.detail_testcase", pid=pid, tid=tc.id))


@bp.get("/p/<int:pid>/tests/<int:tid>")
def detail_testcase(pid, tid):
    project = db.get_or_404(Project, pid)
    tc = get_testcase(pid, tid)
    return render_template(
        "testcases/detail.html", project=project, tc=tc, status=latest_test_status(tc)
    )