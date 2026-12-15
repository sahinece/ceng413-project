import os

from flask import Flask
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from models import db
from pages.projects import bp as projects_bp
from pages.requirements import bp as requirements_bp
from pages.sprints import bp as sprints_bp
from pages.testcases import bp as testcases_bp


def database_url():
    """VibeHub'da DATABASE_URL gelir; yoksa (kendi bilgisayarımızda) SQLite dosyası kullanılır."""
    url = os.environ.get("DATABASE_URL", "sqlite:///local.db")
    # SQLAlchemy, PostgreSQL için "postgresql+psycopg://" ile başlayan adres ister.
    if url.startswith("postgres://"):
        url = "postgresql+psycopg://" + url[len("postgres://"):]
    elif url.startswith("postgresql://"):
        url = "postgresql+psycopg://" + url[len("postgresql://"):]
    return url


app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = database_url()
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



@app.get("/readyz")
def readyz():
    try:
        db.session.execute(text("SELECT 1"))
        return "ready"
    except SQLAlchemyError:
        return "database not ready", 503