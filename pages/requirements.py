from flask import Blueprint

bp = Blueprint("requirements", __name__)


@bp.get("/p/<int:pid>/requirements")
def list_requirements(pid):
    return "Gereksinimler sayfası: Kişi 2 yapacak"