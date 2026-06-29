from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required
from app import db
from app.models import Job, Candidate, CandidateScore, InterviewQuestion
from app.agents.semantic_agent import calculate_semantic_similarity, build_candidate_text, generate_embedding
from app.agents.behavioral_agent import analyze_behavioral_traits
from app.agents.ranking_agent import (calculate_skills_score, calculate_experience_score,
                                       calculate_education_score, calculate_final_score, generate_explanation)
from app.agents.interview_agent import generate_interview_questions
import json

ranking_bp = Blueprint('ranking', __name__)

@ranking_bp.route('/run/<int:job_id>', methods=['POST'])
@jwt_required()
def run_ranking(job_id):
    job = Job.query.get_or_404(job_id)
    candidates = Candidate.query.all()
    if not candidates:
        return jsonify({'error':'No candidates found. Upload resumes first.'}), 404

    required_skills = json.loads(job.required_skills or '[]')
    preferred_skills = json.loads(job.preferred_skills or '[]')
    edu_level = job.education_level or "Bachelor's"
    exp_years = job.experience_years or 0
    job_embedding = json.loads(job.embedding or '[]')

    scored = []
    for cand in candidates:
        try:
            cand_emb = json.loads(cand.embedding or '[]')
            if not cand_emb:
                cand_emb = generate_embedding(build_candidate_text(cand.to_dict()))
                cand.embedding = json.dumps(cand_emb)
                db.session.add(cand)

            semantic = calculate_semantic_similarity(job_embedding, cand_emb) if job_embedding and cand_emb else 50.0
            skills_r = calculate_skills_score(json.loads(cand.skills or '[]'), required_skills, preferred_skills)
            exp_r = calculate_experience_score(cand.years_of_experience or 0, exp_years)
            edu_r = calculate_education_score(json.loads(cand.education or '[]'), edu_level)
            beh = analyze_behavioral_traits(cand.resume_text or '')
            final = calculate_final_score(semantic, skills_r['score'], exp_r['score'], edu_r['score'], beh['overall_score'])
            expl = generate_explanation(cand.name or 'Unknown', job.title, skills_r, exp_r, edu_r, beh, final)

            existing = CandidateScore.query.filter_by(candidate_id=cand.id, job_id=job_id).first()
            rec = existing or CandidateScore(candidate_id=cand.id, job_id=job_id)
            rec.semantic_score = semantic
            rec.skills_score = skills_r['score']
            rec.experience_score = exp_r['score']
            rec.education_score = edu_r['score']
            rec.behavioral_score = beh['overall_score']
            rec.final_score = final
            rec.explanation = json.dumps(expl)
            rec.behavioral_indicators = json.dumps(beh['scores'])
            db.session.add(rec)
            scored.append({'final_score':final,'record':rec})
        except Exception as e:
            print(f"[Ranking] Error scoring candidate {cand.id}: {e}")
            continue

    db.session.commit()
    scored.sort(key=lambda x: x['final_score'], reverse=True)
    for i, s in enumerate(scored):
        s['record'].rank = i+1
    db.session.commit()

    rankings = CandidateScore.query.filter_by(job_id=job_id).order_by(CandidateScore.final_score.desc()).all()
    return jsonify({'message':f'Ranked {len(rankings)} candidates','rankings':[r.to_dict() for r in rankings]}), 200

@ranking_bp.route('/<int:job_id>', methods=['GET'])
@jwt_required()
def get_rankings(job_id):
    Job.query.get_or_404(job_id)
    scores = CandidateScore.query.filter_by(job_id=job_id).order_by(CandidateScore.final_score.desc()).all()
    return jsonify([s.to_dict() for s in scores]), 200

@ranking_bp.route('/interview/<int:candidate_id>/<int:job_id>', methods=['POST'])
@jwt_required()
def generate_questions(candidate_id, job_id):
    cand = Candidate.query.get_or_404(candidate_id)
    job = Job.query.get_or_404(job_id)
    score = CandidateScore.query.filter_by(candidate_id=candidate_id, job_id=job_id).first()
    qs = generate_interview_questions(cand.to_dict(), job.to_dict(), score.to_dict() if score else {})
    existing = InterviewQuestion.query.filter_by(candidate_id=candidate_id, job_id=job_id).first()
    iq = existing or InterviewQuestion(candidate_id=candidate_id, job_id=job_id)
    iq.technical_questions = json.dumps(qs.get('technical_questions',[]))
    iq.behavioral_questions = json.dumps(qs.get('behavioral_questions',[]))
    iq.role_questions = json.dumps(qs.get('role_questions',[]))
    db.session.add(iq)
    db.session.commit()
    return jsonify(iq.to_dict()), 200

@ranking_bp.route('/status/<int:score_id>', methods=['PUT'])
@jwt_required()
def update_status(score_id):
    score = CandidateScore.query.get_or_404(score_id)
    data = request.get_json()
    valid = ['new','reviewed','shortlisted','interview','rejected','hired']
    if data.get('status') in valid:
        score.status = data['status']
        db.session.commit()
    return jsonify(score.to_dict()), 200
