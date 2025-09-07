from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
try:
    # Optional: Only used if CSRF enabled
    from flask_wtf.csrf import CSRFProtect
    csrf = CSRFProtect()
except Exception:
    class _Noop:
        def init_app(self, app): ...
    csrf = _Noop()

db = SQLAlchemy()
migrate = Migrate()


# Function:
# Initializes Flask extensions once, then imports them everywhere else.
# Defines:
# db → SQLAlchemy ORM.
# migrate → Flask-Migrate (Alembic).
# csrf → optional CSRF protection.
# Why created:
# Avoids circular imports (all extensions live in one place).
# Cleaner initialization in __init__.py.
# Connected to:
# __init__.py (calls db.init_app(app), migrate.init_app(app, db)).
# models.py (imports db to define models).
