from datetime import datetime, timezone

from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


def now():
    return datetime.now(timezone.utc)


# Çoka-çok bağlantılar:
# bir test case birden çok gereksinimi test edebilir,
# bir gereksinim birden çok sprintte olabilir.
test_case_requirements = db.Table(
    "test_case_requirements",
    db.Column("test_case_id", db.Integer, db.ForeignKey("test_case.id"), primary_key=True),
    db.Column("requirement_id", db.Integer, db.ForeignKey("requirement.id"), primary_key=True),
)

sprint_requirements = db.Table(
    "sprint_requirements",
    db.Column("sprint_id", db.Integer, db.ForeignKey("sprint.id"), primary_key=True),
    db.Column("requirement_id", db.Integer, db.ForeignKey("requirement.id"), primary_key=True),
)


class Project(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    description = db.Column(db.Text, default="")
    archived = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=now)


class Epic(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    project_id = db.Column(db.Integer, db.ForeignKey("project.id"), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, default="")
    priority = db.Column(db.String(10), default="medium")  # high / medium / low


class Requirement(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    project_id = db.Column(db.Integer, db.ForeignKey("project.id"), nullable=False)
    epic_id = db.Column(db.Integer, db.ForeignKey("epic.id"), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, default="")
    acceptance_criteria = db.Column(db.Text, default="")
    priority = db.Column(db.String(10), default="medium")
    updated_at = db.Column(db.DateTime, default=now, onupdate=now)

    epic = db.relationship("Epic", backref="requirements")

    @property
    def code(self):
        return f"REQ-{self.id}"


class TestCase(db.Model):
    __test__ = False
    id = db.Column(db.Integer, primary_key=True)
    project_id = db.Column(db.Integer, db.ForeignKey("project.id"), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, default="")

    steps = db.relationship("TestStep", order_by="TestStep.position", cascade="all, delete-orphan")
    requirements = db.relationship("Requirement", secondary=test_case_requirements, backref="test_cases")
    runs = db.relationship("TestRun", order_by="TestRun.id.desc()", cascade="all, delete-orphan")

    @property
    def code(self):
        return f"TC-{self.id}"


class TestStep(db.Model):
    __test__ = False
    id = db.Column(db.Integer, primary_key=True)
    test_case_id = db.Column(db.Integer, db.ForeignKey("test_case.id"), nullable=False)
    position = db.Column(db.Integer, nullable=False)
    action = db.Column(db.Text, nullable=False)
    expected = db.Column(db.Text, default="")


class Sprint(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    project_id = db.Column(db.Integer, db.ForeignKey("project.id"), nullable=False)
    name = db.Column(db.String(120), nullable=False)
    goal = db.Column(db.Text, default="")
    start_date = db.Column(db.String(10), default="")
    end_date = db.Column(db.String(10), default="")
    state = db.Column(db.String(10), default="planned")  # planned / active / closed

    requirements = db.relationship("Requirement", secondary=sprint_requirements, backref="sprints")


class TestRun(db.Model):
    __test__ = False
    id = db.Column(db.Integer, primary_key=True)
    test_case_id = db.Column(db.Integer, db.ForeignKey("test_case.id"), nullable=False)
    sprint_id = db.Column(db.Integer, db.ForeignKey("sprint.id"), nullable=True)
    executed_by = db.Column(db.String(50), default="")
    note = db.Column(db.Text, default="")
    created_at = db.Column(db.DateTime, default=now)

    results = db.relationship("StepResult", order_by="StepResult.position", cascade="all, delete-orphan")


class StepResult(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    run_id = db.Column(db.Integer, db.ForeignKey("test_run.id"), nullable=False)
    position = db.Column(db.Integer, nullable=False)
    action = db.Column(db.Text, default="")
    expected = db.Column(db.Text, default="")
    result = db.Column(db.String(10), default="not_run")  # not_run / passed / failed / blocked
    actual = db.Column(db.Text, default="")