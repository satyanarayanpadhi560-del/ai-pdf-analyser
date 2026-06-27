from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

db = SQLAlchemy()


class User(db.Model, UserMixin):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    is_admin = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    analyses = db.relationship(
        "Analysis", backref="user", lazy=True, cascade="all, delete-orphan"
    )

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def to_dict(self):
        return {
            "id": self.id,
            "username": self.username,
            "email": self.email,
            "is_admin": self.is_admin,
            "created_at": self.created_at.isoformat()
        }


class Analysis(db.Model):
    __tablename__ = "analysis_history"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    filename = db.Column(db.String(255), nullable=False)
    full_text = db.Column(db.Text, nullable=False)
    summary = db.Column(db.Text, nullable=False)
    keywords = db.Column(db.Text, nullable=False)
    word_count = db.Column(db.Integer, default=0)
    char_count = db.Column(db.Integer, default=0)
    page_count = db.Column(db.Integer, default=0)
    sentence_count = db.Column(db.Integer, default=0)
    file_size_kb = db.Column(db.Float, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self, include_text=False):
        data = {
            "id": self.id,
            "user_id": self.user_id,
            "filename": self.filename,
            "summary": self.summary,
            "keywords": self.keywords,
            "word_count": self.word_count,
            "char_count": self.char_count,
            "page_count": self.page_count,
            "sentence_count": self.sentence_count,
            "file_size_kb": self.file_size_kb,
            "created_at": self.created_at.isoformat()
        }
        if include_text:
            data["full_text"] = self.full_text
        return data