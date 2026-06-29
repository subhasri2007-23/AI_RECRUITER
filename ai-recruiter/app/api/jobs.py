from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models import Job
from app.agents.jd_agent import analyze_job_description
from app.agents.semantic_agent import generate_embedding, build_job_text
import json

jobs_bp = Blueprint('jobs', __name__)

@jobs_bp.route('/', methods=['GET'])
@jwt_required()
def get_jobs():
    status = request.args.get('status')
    q = Job.query
    if status:
        q = q.filter_by(status=status)
    return jsonify([j.to_dict() for j in q.order_by(Job.created_at.desc()).all()]), 200

@jobs_bp.route('/<int:job_id>', methods=['GET'])
@jwt_required()
def get_job(job_id):
    job = Job.query.get_or_404(job_id)
    data = job.to_dict()
    if job.structured_requirements:
        try:
            data['structured_requirements'] = json.loads(job.structured_requirements)
        except:
            data['structured_requirements'] = {}
    return jsonify(data), 200

@jobs_bp.route('/', methods=['POST'])
@jwt_required()
def create_job():
    user_id = get_jwt_identity()
    data = request.get_json()
    if not data or not all(k in data for k in ['title','description']):
        return jsonify({'error':'title and description are required'}), 400

    structured = analyze_job_description(data['title'], data['description'])

    req_skills = data.get('required_skills') or structured.get('required_skills', [])
    pref_skills = data.get('preferred_skills') or structured.get('preferred_skills', [])
    exp_years = data.get('experience_years') or structured.get('experience_requirements', {}).get('min_years', 0)
    edu_level = data.get('education_level') or structured.get('education_requirements', {}).get('level', "Bachelor's")

    job = Job(
        title=data['title'], department=data.get('department',''),
        description=data['description'],
        required_skills=json.dumps(req_skills), preferred_skills=json.dumps(pref_skills),
        experience_years=int(exp_years or 0), education_level=edu_level,
        location=data.get('location',''), job_type=data.get('job_type','Full-time'),
        status=data.get('status','active'), structured_requirements=json.dumps(structured),
        created_by=int(user_id)
    )
    job_text = build_job_text({'title':job.title,'description':job.description,
                               'required_skills':req_skills,'preferred_skills':pref_skills})
    job.embedding = json.dumps(generate_embedding(job_text))
    db.session.add(job)
    db.session.commit()
    result = job.to_dict()
    result['structured_requirements'] = structured
    return jsonify(result), 201

@jobs_bp.route('/<int:job_id>', methods=['PUT'])
@jwt_required()
def update_job(job_id):
    job = Job.query.get_or_404(job_id)
    data = request.get_json()
    fields = ['title','description','department','location','job_type','status','education_level']
    for f in fields:
        if f in data:
            setattr(job, f, data[f])
    if 'required_skills' in data:
        job.required_skills = json.dumps(data['required_skills'])
    if 'preferred_skills' in data:
        job.preferred_skills = json.dumps(data['preferred_skills'])
    if 'experience_years' in data:
        job.experience_years = int(data['experience_years'] or 0)
    if 'description' in data:
        structured = analyze_job_description(job.title, job.description)
        job.structured_requirements = json.dumps(structured)
    job_text = build_job_text({'title':job.title,'description':job.description,
                               'required_skills':json.loads(job.required_skills or '[]'),
                               'preferred_skills':json.loads(job.preferred_skills or '[]')})
    job.embedding = json.dumps(generate_embedding(job_text))
    db.session.commit()
    return jsonify(job.to_dict()), 200

@jobs_bp.route('/<int:job_id>', methods=['DELETE'])
@jwt_required()
def delete_job(job_id):
    job = Job.query.get_or_404(job_id)
    db.session.delete(job)
    db.session.commit()
    return jsonify({'message':'Job deleted'}), 200
