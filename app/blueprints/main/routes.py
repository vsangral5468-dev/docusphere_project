import os
from flask import render_template, send_from_directory
from . import main_bp
from .. import login_required
from ...models import Task
from ...quotes import get_quote_of_the_day

@main_bp.route('/home')
@login_required
def home():
    quote = get_quote_of_the_day()
    tasks = Task.query.order_by(Task.id.desc()).all()
    return render_template('home.html', daily_quote=quote, tasks=tasks)

@main_bp.route('/uploads/<path:folder>/<path:filename>')
@login_required
def uploaded_file(folder, filename):
    # Send file from uploads dir
    from flask import current_app
    base = current_app.config['UPLOAD_ROOT']
    return send_from_directory(os.path.join(base, folder), filename)
