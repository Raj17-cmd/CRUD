# app/__init__.py
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_login import LoginManager
from .config import Config

# GLOBAL INSTANCES (App Factory ke liye)
db = SQLAlchemy()
migrate = Migrate()

def create_app():
    """
    Flask Application Factory
    Returns: Configured Flask app instance
    """
    # 1. CREATE FLASK APP
    app = Flask(__name__)
    app.config.from_object(Config)  # Load settings from config.py (.env se)

    # 2. INITIALIZE EXTENSIONS
    db.init_app(app)           # SQLAlchemy connect
    migrate.init_app(app, db)  # Flask-Migrate connect

    # 3. REGISTER USER MODEL (Factory Pattern)
    from .models import get_user_model
    User = get_user_model(db)
    app.User = User  # App ke saath attach kiya — routes mein use hoga

    # 4. REGISTER BLUEPRINTS (Routes)
    from .routes import main, init_login
    app.register_blueprint(main)

    # 5. INITIALIZE LOGIN MANAGER
    init_login(app)

    # 6. (OPTIONAL) CREATE TABLES VIA MIGRATION — NOT db.create_all()

    return app