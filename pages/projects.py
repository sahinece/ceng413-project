from flask import Blueprint, redirect, render_template, request, url_for

from models import Project, db

bp = Blueprint("projects", __name__)


@bp.get("/")
def home():
    projects = Project.query.order_by(Project.id).all()
    return render_template("projects/list.html", projects=projects)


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
    return render_template("projects/overview.html", project=project)