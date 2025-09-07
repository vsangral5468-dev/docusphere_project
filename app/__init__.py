import os
from flask import Flask
from dotenv import load_dotenv
from sqlalchemy import text   # ✅ needed for FTS5 CREATE

from .config import get_config
from .extensions import db, migrate, csrf
from .blueprints.auth import auth_bp
from .blueprints.main import main_bp
from .blueprints.dashboard import dashboard_bp
from .blueprints.upload import upload_bp
from .blueprints.tasks import tasks_bp
from .blueprints.feedback import feedback_bp
from .services.ocr import init_ocr

def create_app():
    load_dotenv()  # Load variables from .env+
    app = Flask(
        __name__,
        instance_relative_config=True,
        template_folder="templates",
        static_folder="static"
    )

    # Apply config
    app.config.from_object(get_config())

    # Ensure instance and upload directories exist
    os.makedirs(app.instance_path, exist_ok=True)
    os.makedirs(app.config["UPLOAD_ROOT"], exist_ok=True)

    # Initialize extensions
    db.init_app(app)
    migrate.init_app(app, db)

    # CSRF is optional; enable when ready (templates will need tokens).
    if str(app.config.get("WTF_CSRF_ENABLED", "False")).lower() == "true":
        csrf.init_app(app)

    # Set up OCR backend path if provided
    init_ocr(app)

    # Register blueprints
    app.register_blueprint(auth_bp)
    app.register_blueprint(main_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(upload_bp)
    app.register_blueprint(tasks_bp)
    app.register_blueprint(feedback_bp)

    # Create tables + FTS5 index if not present
    with app.app_context():
        db.create_all()
        try:
            db.session.execute(text(
                "CREATE VIRTUAL TABLE IF NOT EXISTS file_index USING fts5("
                " filename, folder, content, file_id UNINDEXED)"
            ))
            db.session.commit()
            app.logger.info("FTS5 file_index table ensured.")
        except Exception as e:
            app.logger.warning(
                "Could not create FTS5 table (ok if unsupported): %s", e
            )
            db.session.rollback()

    return app


# Function:
# The application factory (create_app).
# Loads config (.env, Config class).
# Sets up extensions (db, migrations, csrf).
# Creates folders (instance/, uploads folder).
# Registers all blueprints (auth, main, dashboard, upload, tasks, feedback).
# Ensures the FTS5 index exists for search.
# Why created:
# Central point for initializing and wiring up your app.
# Follows Flask’s application factory pattern → keeps app modular.
# Connected to:
# run.py (calls create_app()).
# All blueprints (auth_bp, dashboard_bp, etc.).
# Database models (db.create_all()).
# Summary
# __init__.py → builds the app (registers everything, ensures DB + FTS).
# config.py → holds app settings (DB, upload folder, secret key, CSRF).
# extensions.py → initializes extensions (db, migrate, csrf).
# models.py → defines database schema (User, Task, Feedback, File).
# quotes.py → tiny helper for daily quotes.
