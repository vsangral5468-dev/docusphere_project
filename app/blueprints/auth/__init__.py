from flask import Blueprint
auth_bp = Blueprint('auth', __name__)
# Import routes so that they are registered with auth_bp.
# Ensure that you register auth_bp with your application (e.g. via app.register_blueprint(auth_bp)).
from . import routes  # noqa
