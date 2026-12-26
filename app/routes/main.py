from flask import Blueprint, abort, current_app, flash, redirect, render_template, request, url_for
from flask_login import login_user, logout_user

from app import db, sandbox
from app.access import home_for, safe_next
from app.clinic import DEPARTMENTS, next_free
from app.models import Doctor, User
from app.seed import DEMO_USERS

bp = Blueprint('main', __name__)


@bp.get('/')
def index():
    doctors = {name: [] for name in DEPARTMENTS}
    for d in Doctor.query.join(User).filter(User.open).order_by(User.name):
        doctors.setdefault(d.specialization, []).append((d, next_free(d)))
    return render_template('index.html', doctors=doctors)


@bp.post('/demo/<role>')
def demo(role):
    user = User.query.filter_by(username=DEMO_USERS.get(role)).first()
    if not user:
        abort(404)
    if not login_user(user):
        flash('You closed this account from the front desk. Start the demo again to use it.')
        return redirect(url_for('main.index'))
    return redirect(safe_next(request.form.get('next')) or home_for(user))


@bp.post('/demo-reset')
def demo_reset():
    logout_user()
    if current_app.config['SANDBOX']:
        db.session.remove()
        sandbox.reset()
        flash('Sample data is back to how it started.')
    return redirect(url_for('main.index'))
