# app/routes.py
from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from app import db  # SQLAlchemy instance

# BLUEPRINT
main = Blueprint('main', __name__)

# LOGIN MANAGER
login_manager = LoginManager()
login_manager.login_view = 'main.login'
login_manager.login_message = 'Please log in to access this page.'
login_manager.login_message_category = 'info'

# USER LOADER
@login_manager.user_loader
def load_user(user_id):
    User = current_app.User
    user = User.query.get(int(user_id))
    return FlaskUser(user) if user else None

# FLASK-LOGIN USER WRAPPER
class FlaskUser(UserMixin):
    def __init__(self, user):
        self.id = user.id
        self.username = user.username

# ==================== ROUTES ====================

@main.route('/')
def home():
    return render_template('home.html')

@main.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        User = current_app.User

        if User.query.filter_by(username=username).first():
            flash('Username already exists!', 'danger')
            return redirect(url_for('main.register'))

        user = User(username=username)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()

        flash('Registered successfully! Please log in.', 'success')
        return redirect(url_for('main.login'))

    return render_template('register.html')

@main.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        User = current_app.User
        user = User.query.filter_by(username=username).first()

        if user and user.check_password(password):
            login_user(FlaskUser(user))
            flash(f'Welcome back, {username}!', 'success')
            return redirect(url_for('main.welcome'))
        else:
            flash('Invalid username or password', 'danger')

    return render_template('login.html')

@main.route('/welcome')
@login_required
def welcome():
    return render_template('welcome.html')

@main.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out.', 'info')
    return redirect(url_for('main.home'))

# ==================== CRUD ROUTES ====================

@main.route('/users')
@login_required
def list_users():
    """READ — All users"""
    users = current_app.User.query.all()
    return render_template('users.html', users=users)

@main.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    """UPDATE — Edit username/password"""
    user = current_user._get_current_object()
    User = current_app.User

    if request.method == 'POST':
        new_username = request.form.get('username')
        new_password = request.form.get('password')

        if new_username and new_username != user.username:
            if User.query.filter_by(username=new_username).first():
                flash('Username already taken!', 'danger')
            else:
                user.username = new_username
                flash('Username updated!', 'success')

        if new_password:
            user.set_password(new_password)
            flash('Password updated!', 'success')

        db.session.commit()
        return redirect(url_for('main.welcome'))

    return render_template('profile.html', user=user)

@main.route('/delete', methods=['POST'])
@login_required
def delete_account():
    """DELETE — Delete own account"""
    user = current_user._get_current_object()
    db.session.delete(user)
    db.session.commit()
    logout_user()
    flash('Your account has been deleted.', 'info')
    return redirect(url_for('main.home'))

# INITIALIZE LOGIN MANAGER
def init_login(app):
    login_manager.init_app(app)