import os
import secrets


class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or secrets.token_hex(32)
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or \
        'sqlite:///' + os.path.join(os.path.abspath(os.path.dirname(__file__)), 'app.db')

    # The clock on the hospital wall, wherever the server is.
    TIMEZONE = os.environ.get('HOSPITAL_TIMEZONE', 'Asia/Kolkata')

    # On the public demo every visitor gets a private copy of the sample data.
    SANDBOX = bool(os.environ.get('VERCEL') or os.environ.get('SANDBOX'))
    SANDBOX_DIR = os.environ.get('SANDBOX_DIR', '/tmp/hospital')

    # Set your own before putting this online with real data.
    ADMIN_PASSWORD = os.environ.get('ADMIN_PASSWORD', 'admin123')

    WTF_CSRF_TIME_LIMIT = None
    SESSION_COOKIE_SAMESITE = 'Lax'
    SESSION_COOKIE_SECURE = bool(os.environ.get('VERCEL'))
