from app.extensions import db
from datetime import datetime, timezone


class Quiz(db.Model):
    __tablename__ = "quizzes"

    id              = db.Column(db.Integer, primary_key=True)
    topic           = db.Column(db.String(255), nullable=False)
    difficulty      = db.Column(db.String(50),  nullable=False, default="medium")
    total_questions = db.Column(db.Integer,      nullable=False, default=5)
    created_at      = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    created_by      = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)

    questions = db.relationship(
        "Question", backref="quiz", lazy=True, cascade="all, delete-orphan"
    )

    def to_dict(self):
        return {
            "id":              self.id,
            "topic":           self.topic,
            "difficulty":      self.difficulty,
            "total_questions": self.total_questions,
            "created_at":      self.created_at.isoformat(),
        }

    def to_dict_detail(self):
        return {
            "id":              self.id,
            "topic":           self.topic,
            "difficulty":      self.difficulty,
            "total_questions": self.total_questions,
            "created_at":      self.created_at.isoformat(),
            "questions":       [q.to_dict() for q in self.questions],
        }
