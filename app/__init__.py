from flask import Flask, flash, redirect, url_for
from flask_login import LoginManager
from flask_sqlalchemy import SQLAlchemy
from flask_wtf.csrf import CSRFError, CSRFProtect
from werkzeug.security import generate_password_hash

from app import sandbox
from app.demo import SandboxSession, build_sample
from config import Config

db = SQLAlchemy(session_options={'class_': SandboxSession})
csrf = CSRFProtect()
login = LoginManager()
login.login_view = 'auth.login'
login.login_message = 'Please sign in to open that page.'


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    db.init_app(app)
    login.init_app(app)
    csrf.init_app(app)
    if app.config['SANDBOX']:
        sandbox.init_sandbox(app, build_sample, settle=db.session.remove)

    from app.routes import admin, auth, doctor, main, patient
    app.register_blueprint(main.bp)
    app.register_blueprint(auth.bp, url_prefix='/auth')
    app.register_blueprint(admin.bp, url_prefix='/admin')
    app.register_blueprint(doctor.bp, url_prefix='/doctor')
    app.register_blueprint(patient.bp, url_prefix='/patient')

    from app.clinic import DEPARTMENTS, clock, nice_day, now
    app.jinja_env.filters.update(clock=clock, day=nice_day)
    app.jinja_env.globals.update(DEPARTMENTS=DEPARTMENTS, now=now)

    @app.errorhandler(CSRFError)
    def stale_form(error):
        flash('That page had been open too long. Please try again.')
        return redirect(url_for('main.index'))

    return app


def setup_db(app):
    """Create the local database and fill it with sample data the first time."""
    from app.models import User
    from app.seed import seed
    with app.app_context():
        db.create_all()
        if not User.query.first():
            password = app.config['ADMIN_PASSWORD']
            seed(db.session, generate_password_hash(password) if password else '!')
