from functools import wraps
from urllib.parse import urlsplit

from flask import flash, redirect, url_for
from flask_login import current_user, login_required

HOME = {'admin': 'admin.dashboard', 'doctor': 'doctor.dashboard', 'patient': 'patient.dashboard'}


def only(role):
    def wrap(view):
        @wraps(view)
        @login_required
        def checked(*args, **kwargs):
            if current_user.role != role:
                flash("Your account can't open that page.")
                return redirect(home_for(current_user))
            return view(*args, **kwargs)
        return checked
    return wrap


def home_for(user):
    return url_for(HOME[user.role])


def safe_next(target):
    """Only follow links back into this site."""
    parts = urlsplit(target or '')
    ok = target and target.startswith('/') and target[1:2] not in ('/', '\\') and not parts.netloc and not parts.scheme
    return target if ok else None
