from flask import Blueprint

bp = Blueprint('main', __name__)

from flask import render_template

@bp.route('/')
def index():
    return render_template('index.html', title='Home')
