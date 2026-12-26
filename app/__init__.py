from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from app import sandbox
from app.demo import SandboxSession, build_sample
from config import Config

db = SQLAlchemy(session_options={'class_': SandboxSession})
login = LoginManager()
login.login_view = 'auth.login'

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    db.init_app(app)
    login.init_app(app)
    if app.config['SANDBOX']:
        sandbox.init_sandbox(app, build_sample, settle=db.session.remove)

    # Register Blueprints
    from app.routes.auth import bp as auth_bp
    app.register_blueprint(auth_bp, url_prefix='/auth')

    from app.routes.admin import bp as admin_bp
    app.register_blueprint(admin_bp, url_prefix='/admin')

    from app.routes.doctor import bp as doctor_bp
    app.register_blueprint(doctor_bp, url_prefix='/doctor')

    from app.routes.patient import bp as patient_bp
    app.register_blueprint(patient_bp, url_prefix='/patient')

    from app.routes.main import bp as main_bp
    app.register_blueprint(main_bp)

    return app


def setup_db(app):
    """Create the local database and fill it with sample data the first time."""
    from app.models import User
    from app.seed import seed
    with app.app_context():
        db.create_all()
        if not User.query.first():
            seed(db.session, app.config['ADMIN_PASSWORD'])
