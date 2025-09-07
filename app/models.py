from datetime import datetime
from .extensions import db

class User(db.Model):
    __tablename__ = 'users'
    id       = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)


class Task(db.Model):
    __tablename__ = 'tasks'
    id          = db.Column(db.Integer, primary_key=True)
    timestamp   = db.Column(db.String(50), nullable=False)
    action      = db.Column(db.String(200), nullable=False)
    created_by  = db.Column(db.String(80), nullable=False)
    priority    = db.Column(db.String(20), nullable=False, default="Normal")
    remarks     = db.Column(db.String(200))


class Feedback(db.Model):
    __tablename__ = 'feedback'
    id      = db.Column(db.Integer, primary_key=True)
    name    = db.Column(db.String(80), nullable=False)
    comment = db.Column(db.String(500), nullable=False)


class File(db.Model):
    __tablename__ = "files"

    id = db.Column(db.Integer, primary_key=True)
    filename = db.Column(db.String(255), nullable=False)
    folder = db.Column(db.String(255), nullable=True)
    file_type = db.Column(db.String(50), nullable=True)
    pertain_to = db.Column(db.String(255), nullable=True)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    extracted_text = db.Column(db.Text, nullable=True)

    # ✅ New column for tags
    tags = db.Column(db.Text, nullable=True)

    def __repr__(self):
        return f"<File {self.filename}>"
    
# Function:
# Defines all your database tables (models):
# User → login/auth.
# Task → task management log.
# Feedback → user feedback.
# File → uploaded files (filename, folder, type, extracted text, tags).
# Why created:
# ORM layer → Python objects map to database tables.
# Central definition of data schema.
# Connected to:
# Upload blueprint (creates File rows).
# Search (FTS index references File).
# Dashboard (queries stats, recent files).
