from flask import Blueprint

# This makes every route in this blueprint live under /upload
upload_bp = Blueprint("upload", __name__, url_prefix="/upload")

# Import routes after the blueprint is created
from . import routes  # noqa
