from flask import render_template, request, redirect, flash
from . import tasks_bp
from .. import login_required
from ...extensions import db
from ...models import Task

@tasks_bp.route('/tasks')
@login_required
def tasks_page():
    return render_template('tasks.html')

@tasks_bp.route('/add_task', methods=['POST'])
@login_required
def add_task():
    name        = request.form['task_name']
    received    = request.form['received']
    assigned_by = request.form['assigned_by']
    remarks     = request.form['remarks']

    new = Task(
        timestamp  = received,
        action     = name,
        created_by = assigned_by,
        priority   = "Normal",
        remarks    = remarks
    )
    db.session.add(new)
    db.session.commit()
    return redirect('/home')

@tasks_bp.route('/edit_task/<int:task_id>', methods=['GET', 'POST'])
@login_required
def edit_task(task_id):
    from ...models import Task
    task = Task.query.get_or_404(task_id)
    if request.method == 'POST':
        task.remarks = request.form['remarks']
        db.session.commit()
        flash('Task updated!')
        return redirect('/home')
    return render_template('edit_task.html', task=task)

@tasks_bp.route('/delete_task/<int:task_id>', methods=['POST'])
@login_required
def delete_task(task_id):
    task = Task.query.get_or_404(task_id)
    db.session.delete(task)
    db.session.commit()
    flash(f'Task "{task.action}" deleted.')
    return redirect('/home')
