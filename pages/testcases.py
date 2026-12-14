from flask import Blueprint

bp = Blueprint("testcases", __name__)


@bp.get("/p/<int:pid>/tests")
def list_testcases(pid):
    return "Test case sayfası: Kişi 3 yapacak"