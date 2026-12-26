from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_user, logout_user

from app import db
from app.access import home_for, safe_next
from app.forms import AccountForm, LoginForm
from app.models import User

bp = Blueprint('auth', __name__)


@bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(home_for(current_user))
    form, error = LoginForm(), None
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()
        if not user or not user.check_password(form.password.data):
            error = "That username and password don't match."
        elif not login_user(user):
            error = 'This account has been closed. Please ask the front desk.'
        else:
            return redirect(safe_next(request.args.get('next')) or home_for(user))
    return render_template('auth/login.html', form=form, error=error)


@bp.post('/logout')
def logout():
    logout_user()
    return redirect(url_for('main.index'))


@bp.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(home_for(current_user))
    form = AccountForm()
    if form.validate_on_submit():
        user = User(username=form.username.data, email=form.email.data, role='patient', name=form.name.data, phone=form.phone.data)
        user.set_password(form.password.data)
        db.session.add(user)
        db.session.commit()
        login_user(user)
        return redirect(home_for(user))
    return render_template('auth/register.html', form=form)
