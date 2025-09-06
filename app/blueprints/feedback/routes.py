from flask import render_template, request, redirect, flash
from . import feedback_bp
from .. import login_required
from ...extensions import db
from ...models import Feedback

@feedback_bp.route('/feedback', methods=['GET','POST'])
@login_required
def feedback():
    if request.method == 'POST':
        fb = Feedback(name=request.form['name'], comment=request.form['comment'])
        db.session.add(fb)
        db.session.commit()
        flash('Thank you for your feedback!')
        return redirect('/feedback')
    feedbacks = Feedback.query.order_by(Feedback.id.desc()).all()
    return render_template('feedback.html', feedbacks=feedbacks)
