from flask import render_template, request, redirect, session, flash, url_for
from werkzeug.security import generate_password_hash, check_password_hash
from . import auth_bp
from ...extensions import db
from ...models import User

@auth_bp.route('/')
def index():
    # Redirect to login page as default entry
    return render_template('login.html')

@auth_bp.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        u = request.form['username']
        p = request.form['password']
        user = User.query.filter_by(username=u).first()
        if user and check_password_hash(user.password, p):
            session['user'] = user.id
            flash('Logged in successfully')
            return redirect('/home')
        flash('Invalid username or password')
        return redirect(url_for('auth.login'))
    return render_template('login.html')

@auth_bp.route('/signup', methods=['GET','POST'])
def signup():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        if User.query.filter_by(username=username).first():
            flash('Username already taken')
            return redirect(url_for('auth.signup'))
        hashed = generate_password_hash(password)
        new_user = User(username=username, password=hashed)
        db.session.add(new_user)
        db.session.commit()
        flash('Signup successful—please log in')
        return redirect(url_for('auth.login'))
    return render_template('signup.html')

@auth_bp.route('/forgot', methods=['GET','POST'])
def forgot():
    if request.method == 'POST':
        flash("This feature is under development.")
        return redirect(url_for('auth.forgot'))
    # Optionally show sample usernames if desired
    usernames = [u.username for u in User.query.all()]
    return render_template('forgot.html', usernames=usernames)

@auth_bp.route('/logout')
def logout():
    session.pop('user', None)
    flash('You have been logged out')
    return redirect(url_for('auth.login'))
