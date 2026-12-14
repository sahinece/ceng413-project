from flask import Blueprint, abort, redirect, render_template, request, url_for

from models import (
    Project,
    Requirement,
    Sprint,
    StepResult,
    TestCase,
    TestRun,
    TestStep,
    db,
)
from status import calc_test_status, latest_test_status

bp = Blueprint("testcases", __name__)

RESULTS = ("not_run", "passed", "failed", "blocked")


def get_testcase(pid, tid):
    tc = db.get_or_404(TestCase, tid)
    if tc.project_id != pid:
        abort(404)
    return tc


def run_status(run):
    return calc_test_status([r.result for r in run.results])


def parse_order(value, default):
    try:
        return int(value)
    except ValueError:
        return default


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
    sprint_names = {s.id: s.name for s in Sprint.query.filter_by(project_id=pid)}
    return render_template(
        "testcases/detail.html",
        project=project,
        tc=tc,
        status=latest_test_status(tc),
        sprint_names=sprint_names,
        run_status=run_status,
    )


@bp.get("/p/<int:pid>/tests/<int:tid>/edit")
def edit_testcase(pid, tid):
    project = db.get_or_404(Project, pid)
    tc = get_testcase(pid, tid)
    requirements = Requirement.query.filter_by(project_id=pid).order_by(Requirement.id).all()
    return render_template(
        "testcases/edit.html", project=project, tc=tc, requirements=requirements, empty_rows=3
    )


@bp.post("/p/<int:pid>/tests/<int:tid>/edit")
def update_testcase(pid, tid):
    tc = get_testcase(pid, tid)
    title = request.form.get("title", "").strip()
    if not title:
        return redirect(url_for("testcases.edit_testcase", pid=pid, tid=tid))
    tc.title = title
    tc.description = request.form.get("description", "").strip()

    orders = request.form.getlist("order")
    actions = request.form.getlist("action")
    expecteds = request.form.getlist("expected")
    deleted = set(request.form.getlist("delete", type=int))

    rows = []
    for i, (order, action, expected) in enumerate(zip(orders, actions, expecteds)):
        if action.strip() and i not in deleted:
            rows.append((parse_order(order, 1000 + i), i, action.strip(), expected.strip()))
    rows.sort()

    tc.steps.clear()
    for position, (_, _, action, expected) in enumerate(rows, start=1):
        tc.steps.append(TestStep(position=position, action=action, expected=expected))

    req_ids = request.form.getlist("requirement_ids", type=int)
    tc.requirements = Requirement.query.filter(
        Requirement.project_id == pid, Requirement.id.in_(req_ids)
    ).all()

    db.session.commit()
    return redirect(url_for("testcases.detail_testcase", pid=pid, tid=tid))


@bp.post("/p/<int:pid>/tests/<int:tid>/copy")
def copy_testcase(pid, tid):
    tc = get_testcase(pid, tid)
    new_tc = TestCase(project_id=pid, title=f"Copy of {tc.title}"[:200], description=tc.description)
    for step in tc.steps:
        new_tc.steps.append(TestStep(position=step.position, action=step.action, expected=step.expected))
    new_tc.requirements = list(tc.requirements)
    db.session.add(new_tc)
    db.session.commit()
    return redirect(url_for("testcases.detail_testcase", pid=pid, tid=new_tc.id))


@bp.get("/p/<int:pid>/tests/<int:tid>/run")
def run_testcase(pid, tid):
    project = db.get_or_404(Project, pid)
    tc = get_testcase(pid, tid)
    sprints = Sprint.query.filter_by(project_id=pid).order_by(Sprint.id).all()
    return render_template(
        "testcases/run.html", project=project, tc=tc, sprints=sprints, results=RESULTS
    )


@bp.post("/p/<int:pid>/tests/<int:tid>/run")
def save_run(pid, tid):
    tc = get_testcase(pid, tid)

    sprint_id = request.form.get("sprint_id", type=int)
    if sprint_id and not Sprint.query.filter_by(id=sprint_id, project_id=pid).first():
        sprint_id = None

    run = TestRun(
        test_case_id=tc.id,
        sprint_id=sprint_id,
        executed_by=request.form.get("executed_by", "").strip()[:50],
        note=request.form.get("note", "").strip(),
    )
    for step in tc.steps:
        result = request.form.get(f"result_{step.id}", "not_run")
        if result not in RESULTS:
            result = "not_run"
        run.results.append(
            StepResult(
                position=step.position,
                action=step.action,
                expected=step.expected,
                result=result,
                actual=request.form.get(f"actual_{step.id}", "").strip(),
            )
        )

    db.session.add(run)
    db.session.commit()
    return redirect(url_for("testcases.detail_testcase", pid=pid, tid=tid))