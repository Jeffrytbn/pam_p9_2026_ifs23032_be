from app.extensions import db
from datetime import datetime, timezone


class RequestLog(db.Model):
    """
    Mencatat setiap request generate quiz ke LLM.
    Pola identik dengan model RequestLog milik asdos.
    """
    __tablename__ = "request_logs"

    id           = db.Column(db.Integer, primary_key=True)
    topic        = db.Column(db.String(255), nullable=False)
    difficulty   = db.Column(db.String(50),  nullable=False)
    total        = db.Column(db.Integer,     nullable=False)
    prompt       = db.Column(db.Text,        nullable=True)
    raw_response = db.Column(db.Text,        nullable=True)
    created_at   = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    def to_dict(self):
        return {
            "id":           self.id,
            "topic":        self.topic,
            "difficulty":   self.difficulty,
            "total":        self.total,
            "created_at":   self.created_at.isoformat(),
        }
