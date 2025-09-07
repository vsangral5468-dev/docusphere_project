import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret")
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # DB: if DATABASE_URL is not provided, default to SQLite in instance/data.db
    _db_url = os.getenv("DATABASE_URL", "").strip()
    if _db_url:
        SQLALCHEMY_DATABASE_URI = _db_url
    else:
        # instance path resolved at runtime by Flask; we place DB into ../instance/data.db
        SQLALCHEMY_DATABASE_URI = "sqlite:///../instance/data.db"

    # Tesseract path (optional)
    TESSERACT_CMD = os.getenv("TESSERACT_CMD", "")

     # If UPLOAD_ROOT is not set, use instance/uploads by default
    UPLOAD_ROOT = os.getenv("UPLOAD_ROOT", os.path.join(BASE_DIR, "..", "instance", "uploads"))
    

    # Optional CSRF toggle
    WTF_CSRF_ENABLED = os.getenv("WTF_CSRF_ENABLED", "False")

def get_config():
    # Single config for now; easily extend to Dev/Prod later
    return Config

# Function:
# Central place for app configuration.
# Loads database URL, upload path, secret key, CSRF toggle, etc.
# Why created:
# Keeps config separate from logic.
# Easy to switch between dev/prod by changing env variables.
# connected to:
# __init__.py → app.config.from_object(get_config()).
