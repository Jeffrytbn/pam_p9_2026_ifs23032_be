from app.extensions import db


class Question(db.Model):
    __tablename__ = "questions"

    id             = db.Column(db.Integer, primary_key=True)
    quiz_id        = db.Column(db.Integer, db.ForeignKey("quizzes.id"), nullable=False)
    question_text  = db.Column(db.Text, nullable=False)
    option_a       = db.Column(db.Text, nullable=False)
    option_b       = db.Column(db.Text, nullable=False)
    option_c       = db.Column(db.Text, nullable=False)
    option_d       = db.Column(db.Text, nullable=False)
    correct_answer = db.Column(db.String(1), nullable=False)   # A / B / C / D
    explanation    = db.Column(db.Text, nullable=True)

    def to_dict(self):
        """Format detail — dipakai di GET /quizzes/<id>"""
        return {
            "id":             self.id,
            "question_text":  self.question_text,
            "option_a":       self.option_a,
            "option_b":       self.option_b,
            "option_c":       self.option_c,
            "option_d":       self.option_d,
            "correct_answer": self.correct_answer,
            "explanation":    self.explanation,
        }

    def to_response_dict(self):
        """Format response generate — dipakai di POST /quizzes/generate"""
        return {
            "question": self.question_text,
            "options": {
                "A": self.option_a,
                "B": self.option_b,
                "C": self.option_c,
                "D": self.option_d,
            },
            "correct_answer": self.correct_answer,
            "explanation":    self.explanation,
        }
