from flask import Blueprint, render_template, redirect
from flask_jwt_extended import verify_jwt_in_request
from functools import wraps

views_bp = Blueprint('views', __name__)

def login_required_page(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        try:
            verify_jwt_in_request(locations=['cookies'])
        except Exception:
            return redirect('/login')
        return f(*args, **kwargs)
    return decorated

@views_bp.route('/')
def index():
    return redirect('/dashboard')

@views_bp.route('/login')
def login_page():
    return render_template('auth/login.html')

@views_bp.route('/register')
def register_page():
    return render_template('auth/register.html')

@views_bp.route('/dashboard')
@login_required_page
def dashboard():
    return render_template('dashboard/index.html')

@views_bp.route('/jobs')
@login_required_page
def jobs():
    return render_template('jobs/index.html')

@views_bp.route('/jobs/new')
@login_required_page
def new_job():
    return render_template('jobs/new.html')

@views_bp.route('/jobs/<int:job_id>')
@login_required_page
def job_detail(job_id):
    return render_template('jobs/detail.html', job_id=job_id)

@views_bp.route('/candidates')
@login_required_page
def candidates():
    return render_template('candidates/index.html')

@views_bp.route('/candidates/upload')
@login_required_page
def upload_candidate():
    return render_template('candidates/upload.html')

@views_bp.route('/candidates/<int:cid>')
@login_required_page
def candidate_detail(cid):
    return render_template('candidates/detail.html', candidate_id=cid)

@views_bp.route('/ranking/<int:job_id>')
@login_required_page
def ranking(job_id):
    return render_template('candidates/ranking.html', job_id=job_id)

@views_bp.route('/analytics')
@login_required_page
def analytics():
    return render_template('analytics/index.html')

@views_bp.route('/chat')
@login_required_page
def chat():
    return render_template('chat/index.html')
