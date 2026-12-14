import os

from flask import Flask

from models import db
from pages.projects import bp as projects_bp
from pages.requirements import bp as requirements_bp
from pages.sprints import bp as sprints_bp
from pages.testcases import bp as testcases_bp

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get("DATABASE_URL", "sqlite:///local.db")
db.init_app(app)

app.register_blueprint(projects_bp)
app.register_blueprint(requirements_bp)
app.register_blueprint(testcases_bp)
app.register_blueprint(sprints_bp)

with app.app_context():
    db.create_all()


@app.get("/healthz")
def healthz():
    return "ok"