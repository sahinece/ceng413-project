from flask import Blueprint, redirect, render_template, request, url_for

from models import Epic, Project, Requirement, db
from status import requirement_status

bp = Blueprint("requirements", __name__)

PRIORITIES = ("high", "medium", "low")

from flask import Blueprint, abort, redirect, render_template, request, url_for

from models import Epic, Project, Requirement, db
from status import latest_test_status, requirement_status

bp = Blueprint("requirements", __name__)

PRIORITIES = ("high", "medium", "low")


@bp.get("/p/<int:pid>/requirements")
def list_requirements(pid):
    project = db.get_or_404(Project, pid)
    epics = Epic.query.filter_by(project_id=pid).order_by(Epic.id).all()
    requirements = Requirement.query.filter_by(project_id=pid).order_by(Requirement.id).all()

    # FR-07: filters come from the address, e.g. ?epic=2&priority=high&status=failed&q=login
    epic_id = request.args.get("epic", type=int)
    priority = request.args.get("priority", "")
    status = request.args.get("status", "")
    text = request.args.get("q", "").strip().lower()

    rows = []
    for r in requirements:
        r_status = requirement_status(r)
        if epic_id and r.epic_id != epic_id:
            continue
        if priority and r.priority != priority:
            continue
        if status and r_status != status:
            continue
        if text and text not in (r.title + " " + r.description).lower():
            continue
        rows.append((r, r_status))

    filters = {"epic": epic_id, "priority": priority, "status": status, "q": text}
    return render_template("requirements/list.html", project=project, epics=epics, rows=rows, filters=filters)


@bp.post("/p/<int:pid>/requirements")
def create_requirement(pid):
    db.get_or_404(Project, pid)
    epic = db.session.get(Epic, request.form.get("epic_id", type=int) or 0)
    title = request.form.get("title", "").strip()
    priority = request.form.get("priority", "medium")
    if epic and epic.project_id == pid and title and priority in PRIORITIES:
        db.session.add(Requirement(
            project_id=pid,
            epic_id=epic.id,
            title=title,
            description=request.form.get("description", "").strip(),
            acceptance_criteria=request.form.get("acceptance_criteria", "").strip(),
            priority=priority,
        ))
        db.session.commit()
    return redirect(url_for("requirements.list_requirements", pid=pid))


def get_requirement(pid, rid):
    """Return the requirement, or 404 if it does not exist or belongs to another project."""
    req = db.get_or_404(Requirement, rid)
    if req.project_id != pid:
        abort(404)
    return req


@bp.get("/p/<int:pid>/requirements/<int:rid>")
def requirement_detail(pid, rid):
    project = db.get_or_404(Project, pid)
    req = get_requirement(pid, rid)
    epics = Epic.query.filter_by(project_id=pid).order_by(Epic.id).all()
    tests = [(tc, latest_test_status(tc)) for tc in req.test_cases]  # FR-08
    return render_template("requirements/detail.html", project=project, req=req, epics=epics,
                           tests=tests, status=requirement_status(req))


@bp.post("/p/<int:pid>/requirements/<int:rid>/edit")
def edit_requirement(pid, rid):
    req = get_requirement(pid, rid)
    epic = db.session.get(Epic, request.form.get("epic_id", type=int) or 0)
    title = request.form.get("title", "").strip()
    priority = request.form.get("priority", "medium")
    if epic and epic.project_id == pid and title and priority in PRIORITIES:
        req.epic_id = epic.id
        req.title = title
        req.description = request.form.get("description", "").strip()
        req.acceptance_criteria = request.form.get("acceptance_criteria", "").strip()
        req.priority = priority
        db.session.commit()
    return redirect(url_for("requirements.requirement_detail", pid=pid, rid=rid))


@bp.post("/p/<int:pid>/requirements/<int:rid>/delete")
def delete_requirement(pid, rid):
    req = get_requirement(pid, rid)
    db.session.delete(req)
    db.session.commit()
    return redirect(url_for("requirements.list_requirements", pid=pid))