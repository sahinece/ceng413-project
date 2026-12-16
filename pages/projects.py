from flask import Blueprint, redirect, render_template, request, url_for

from models import Epic, Project, Requirement, TestCase, TestRun, db
from status import requirement_status

bp = Blueprint("projects", __name__)


@bp.get("/")
def home():
    projects = Project.query.order_by(Project.id).all()
    statuses = [requirement_status(r) for r in Requirement.query.all()]
    stats = {
        "projects": len(projects),
        "requirements": len(statuses),
        "tests": TestCase.query.count(),
        "runs": TestRun.query.count(),
        "verified": statuses.count("verified"),
        "failed": statuses.count("failed"),
    }
    return render_template("projects/list.html", projects=projects, stats=stats)


@bp.post("/projects")
def create_project():
    name = request.form.get("name", "").strip()
    description = request.form.get("description", "").strip()
    if name:
        db.session.add(Project(name=name, description=description))
        db.session.commit()
    return redirect(url_for("projects.home"))


@bp.get("/p/<int:pid>")
def overview(pid):
    project = db.get_or_404(Project, pid)
    epics = Epic.query.filter_by(project_id=pid).order_by(Epic.id).all()
    return render_template("projects/overview.html", project=project, epics=epics)


@bp.post("/p/<int:pid>/epics")
def create_epic(pid):
    db.get_or_404(Project, pid)
    title = request.form.get("title", "").strip()
    description = request.form.get("description", "").strip()
    priority = request.form.get("priority", "medium")
    if title and priority in ("high", "medium", "low"):
        db.session.add(Epic(project_id=pid, title=title, description=description, priority=priority))
        db.session.commit()
    return redirect(url_for("projects.overview", pid=pid))


@bp.post("/p/<int:pid>/edit")
def edit_project(pid):
    project = db.get_or_404(Project, pid)
    name = request.form.get("name", "").strip()
    if name:
        project.name = name
        project.description = request.form.get("description", "").strip()
        db.session.commit()
    return redirect(url_for("projects.overview", pid=pid))


@bp.post("/p/<int:pid>/archive")
def toggle_archive(pid):
    project = db.get_or_404(Project, pid)
    project.archived = not project.archived
    db.session.commit()
    return redirect(url_for("projects.overview", pid=pid))