from flask import Blueprint

bp = Blueprint("sprints", __name__)


@bp.get("/p/<int:pid>/sprints")
def list_sprints(pid):
    return "Sprint sayfası: Kişi 2 yapacak"