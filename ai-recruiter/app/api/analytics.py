from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required
from app import db
from app.models import Job, Candidate, CandidateScore
import json

analytics_bp = Blueprint('analytics', __name__)

@analytics_bp.route('/summary', methods=['GET'])
@jwt_required()
def summary():
    return jsonify({
        'total_candidates': Candidate.query.count(),
        'total_jobs': Job.query.count(),
        'active_jobs': Job.query.filter_by(status='active').count(),
        'total_evaluations': CandidateScore.query.count(),
        'shortlisted': CandidateScore.query.filter_by(status='shortlisted').count(),
        'hired': CandidateScore.query.filter_by(status='hired').count()
    }), 200

@analytics_bp.route('/skills-distribution', methods=['GET'])
@jwt_required()
def skills_distribution():
    skill_count = {}
    for c in Candidate.query.all():
        for s in json.loads(c.skills or '[]'):
            s = s.strip()
            if s:
                skill_count[s] = skill_count.get(s,0) + 1
    sorted_s = sorted(skill_count.items(), key=lambda x: x[1], reverse=True)[:20]
    return jsonify({'labels':[s[0] for s in sorted_s],'values':[s[1] for s in sorted_s]}), 200

@analytics_bp.route('/experience-distribution', methods=['GET'])
@jwt_required()
def experience_distribution():
    buckets = {'0-2 yrs':0,'2-5 yrs':0,'5-8 yrs':0,'8-12 yrs':0,'12+ yrs':0}
    for c in Candidate.query.all():
        y = c.years_of_experience or 0
        if y < 2: buckets['0-2 yrs'] += 1
        elif y < 5: buckets['2-5 yrs'] += 1
        elif y < 8: buckets['5-8 yrs'] += 1
        elif y < 12: buckets['8-12 yrs'] += 1
        else: buckets['12+ yrs'] += 1
    return jsonify({'labels':list(buckets.keys()),'values':list(buckets.values())}), 200

@analytics_bp.route('/score-distribution', methods=['GET'])
@jwt_required()
def score_distribution():
    buckets = {'0-20':0,'20-40':0,'40-60':0,'60-80':0,'80-100':0}
    for s in CandidateScore.query.all():
        fs = s.final_score or 0
        if fs < 20: buckets['0-20'] += 1
        elif fs < 40: buckets['20-40'] += 1
        elif fs < 60: buckets['40-60'] += 1
        elif fs < 80: buckets['60-80'] += 1
        else: buckets['80-100'] += 1
    return jsonify({'labels':list(buckets.keys()),'values':list(buckets.values())}), 200

@analytics_bp.route('/hiring-funnel', methods=['GET'])
@jwt_required()
def hiring_funnel():
    stages = ['new','reviewed','shortlisted','interview','hired']
    return jsonify({
        'labels':[s.title() for s in stages],
        'values':[CandidateScore.query.filter_by(status=s).count() for s in stages]
    }), 200

@analytics_bp.route('/education-distribution', methods=['GET'])
@jwt_required()
def education_distribution():
    levels = {"Bachelor's":0,"Master's":0,'PhD':0,'Diploma':0,'Other':0}
    for c in Candidate.query.all():
        found = False
        for edu in json.loads(c.education or '[]'):
            degree = (edu.get('degree','') if isinstance(edu,dict) else str(edu)).lower()
            if 'phd' in degree or 'doctorate' in degree:
                levels['PhD']+=1; found=True; break
            elif 'master' in degree or 'msc' in degree or 'mba' in degree:
                levels["Master's"]+=1; found=True; break
            elif 'bachelor' in degree or 'bsc' in degree or 'b.tech' in degree or 'btech' in degree:
                levels["Bachelor's"]+=1; found=True; break
            elif 'diploma' in degree:
                levels['Diploma']+=1; found=True; break
        if not found: levels['Other']+=1
    return jsonify({'labels':list(levels.keys()),'values':list(levels.values())}), 200

@analytics_bp.route('/top-candidates', methods=['GET'])
@jwt_required()
def top_candidates():
    scores = CandidateScore.query.order_by(CandidateScore.final_score.desc()).limit(10).all()
    return jsonify([s.to_dict() for s in scores]), 200
