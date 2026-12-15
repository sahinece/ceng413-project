from flask import Blueprint, abort, redirect, render_template, request, url_for

from models import Project, Requirement, Sprint, db
from status import requirement_status

bp = Blueprint("sprints", __name__)

# FR-17: which state can follow which
NEXT_STATES = {
    "planned": ("active",),
    "active": ("closed", "planned"),
    "closed": ("active",),
}
BOARD_COLUMNS = ("no_tests", "waiting", "failed", "verified")


def get_sprint(pid, sid):
    """Return the sprint, or 404 if it does not exist or belongs to another project."""
    sprint = db.get_or_404(Sprint, sid)
    if sprint.project_id != pid:
        abort(404)
    return sprint


def progress(sprint):
    """FR-21: how many requirements of the sprint are verified, out of how many."""
    statuses = [requirement_status(r) for r in sprint.requirements]
    return statuses.count("verified"), len(statuses)


def board_columns(sprint):
    """FR-22: put each requirement of the sprint in the column of its live status."""
    columns = {name: [] for name in BOARD_COLUMNS}
    for r in sprint.requirements:
        columns[requirement_status(r)].append(r)
    return columns


@bp.get("/p/<int:pid>/sprints")
def list_sprints(pid):
    project = db.get_or_404(Project, pid)
    sprints = Sprint.query.filter_by(project_id=pid).order_by(Sprint.id).all()
    rows = [(s, progress(s)) for s in sprints]
    return render_template("sprints/list.html", project=project, rows=rows)


@bp.post("/p/<int:pid>/sprints")
def create_sprint(pid):
    db.get_or_404(Project, pid)
    name = request.form.get("name", "").strip()
    start = request.form.get("start_date", "").strip()
    end = request.form.get("end_date", "").strip()
    if name and not (start and end and end < start):
        db.session.add(Sprint(
            project_id=pid,
            name=name,
            goal=request.form.get("goal", "").strip(),
            start_date=start,
            end_date=end,
            state="planned",
        ))
        db.session.commit()
    return redirect(url_for("sprints.list_sprints", pid=pid))


@bp.get("/p/<int:pid>/sprints/<int:sid>")
def sprint_board(pid, sid):
    project = db.get_or_404(Project, pid)
    sprint = get_sprint(pid, sid)
    in_sprint = {r.id for r in sprint.requirements}
    all_reqs = Requirement.query.filter_by(project_id=pid).order_by(Requirement.id).all()
    others = [r for r in all_reqs if r.id not in in_sprint]
    done, total = progress(sprint)
    return render_template("sprints/board.html", project=project, sprint=sprint,
                           columns=board_columns(sprint), done=done, total=total,
                           others=others, next_states=NEXT_STATES[sprint.state])


@bp.get("/p/<int:pid>/sprints/<int:sid>/board")
def board_fragment(pid, sid):
    """FR-23: only the board part. The page asks for it every few seconds."""
    project = db.get_or_404(Project, pid)
    sprint = get_sprint(pid, sid)
    done, total = progress(sprint)
    return render_template("sprints/_board.html", project=project, sprint=sprint,
                           columns=board_columns(sprint), done=done, total=total)


@bp.post("/p/<int:pid>/sprints/<int:sid>/requirements")
def add_requirement(pid, sid):
    """FR-15: put a requirement into the sprint."""
    sprint = get_sprint(pid, sid)
    req = db.session.get(Requirement, request.form.get("requirement_id", type=int) or 0)
    if req and req.project_id == pid and req not in sprint.requirements:
        sprint.requirements.append(req)
        db.session.commit()
    return redirect(url_for("sprints.sprint_board", pid=pid, sid=sid))


@bp.post("/p/<int:pid>/sprints/<int:sid>/requirements/<int:rid>/remove")
def remove_requirement(pid, sid, rid):
    """FR-16: take a requirement out of the sprint."""
    sprint = get_sprint(pid, sid)
    req = db.session.get(Requirement, rid)
    if req in sprint.requirements:
        sprint.requirements.remove(req)
        db.session.commit()
    return redirect(url_for("sprints.sprint_board", pid=pid, sid=sid))


@bp.post("/p/<int:pid>/sprints/<int:sid>/state")
def change_state(pid, sid):
    """FR-17: planned -> active -> closed (only allowed moves)."""
    sprint = get_sprint(pid, sid)
    new_state = request.form.get("state", "")
    if new_state in NEXT_STATES[sprint.state]:
        sprint.state = new_state
        db.session.commit()
    return redirect(url_for("sprints.sprint_board", pid=pid, sid=sid))