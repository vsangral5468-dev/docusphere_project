from functools import wraps
from flask import session, redirect, flash, url_for
from flask import Blueprint
def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if 'user' not in session:
            flash('Please log in first')
            return redirect(url_for('auth.login'))
        return view(*args, **kwargs)
    return wrapped

