from flask import Blueprint, request, jsonify, current_app
from flask_jwt_extended import jwt_required
from app import db
from app.models import Candidate, CandidateScore
from app.agents.resume_agent import extract_resume_text, analyze_resume
from app.agents.semantic_agent import generate_embedding, build_candidate_text
from app.agents.behavioral_agent import analyze_behavioral_traits
import os, json, uuid
from werkzeug.utils import secure_filename

candidates_bp = Blueprint('candidates', __name__)
ALLOWED = {'pdf','docx','doc'}

def allowed(filename):
    return '.' in filename and filename.rsplit('.',1)[1].lower() in ALLOWED

@candidates_bp.route('/', methods=['GET'])
@jwt_required()
def get_candidates():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    search = request.args.get('search', '')
    q = Candidate.query
    if search:
        q = q.filter(Candidate.name.ilike(f'%{search}%') | Candidate.email.ilike(f'%{search}%'))
    paged = q.order_by(Candidate.created_at.desc()).paginate(page=page, per_page=per_page, error_out=False)
    return jsonify({'candidates':[c.to_dict() for c in paged.items],
                    'total':paged.total,'pages':paged.pages,'page':page}), 200

@candidates_bp.route('/<int:cid>', methods=['GET'])
@jwt_required()
def get_candidate(cid):
    c = Candidate.query.get_or_404(cid)
    data = c.to_dict()
    data['scores'] = [s.to_dict() for s in CandidateScore.query.filter_by(candidate_id=cid).all()]
    return jsonify(data), 200

@candidates_bp.route('/upload', methods=['POST'])
@jwt_required()
def upload_resume():
    if 'resume' not in request.files:
        return jsonify({'error':'No file provided'}), 400
    file = request.files['resume']
    if not file.filename or not allowed(file.filename):
        return jsonify({'error':'Invalid file. Only PDF and DOCX allowed'}), 400

    fname = f"{uuid.uuid4()}_{secure_filename(file.filename)}"
    upload_dir = current_app.config['UPLOAD_FOLDER']
    os.makedirs(upload_dir, exist_ok=True)
    fpath = os.path.join(upload_dir, fname)
    file.save(fpath)

    resume_text = extract_resume_text(fpath)
    if not resume_text.strip():
        return jsonify({'error':'Could not extract text from resume. Ensure it is a readable PDF or DOCX.'}), 422

    parsed = analyze_resume(resume_text)
    behavioral = analyze_behavioral_traits(resume_text, parsed.get('experience',[]))
    emb = generate_embedding(build_candidate_text(parsed))

    c = Candidate(
        name=parsed.get('name','Unknown'),
        email=parsed.get('email',''),
        phone=parsed.get('phone',''),
        location=parsed.get('location',''),
        skills=json.dumps(parsed.get('skills',[])),
        education=json.dumps(parsed.get('education',[])),
        experience=json.dumps(parsed.get('experience',[])),
        projects=json.dumps(parsed.get('projects',[])),
        certifications=json.dumps(parsed.get('certifications',[])),
        achievements=json.dumps(parsed.get('achievements',[])),
        summary=parsed.get('summary',''),
        years_of_experience=float(parsed.get('total_years_experience',0) or 0),
        embedding=json.dumps(emb),
        resume_path=fpath,
        resume_text=resume_text[:10000]
    )
    db.session.add(c)
    db.session.commit()
    result = c.to_dict()
    result['behavioral'] = behavioral
    return jsonify(result), 201

@candidates_bp.route('/<int:cid>', methods=['DELETE'])
@jwt_required()
def delete_candidate(cid):
    c = Candidate.query.get_or_404(cid)
    if c.resume_path and os.path.exists(c.resume_path):
        try:
            os.remove(c.resume_path)
        except:
            pass
    db.session.delete(c)
    db.session.commit()
    return jsonify({'message':'Candidate deleted'}), 200
