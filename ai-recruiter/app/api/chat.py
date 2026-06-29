from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required
from app.models import Candidate, CandidateScore
from app.agents.chat_agent import parse_recruiter_query, generate_chat_response
import json

chat_bp = Blueprint('chat', __name__)

@chat_bp.route('/query', methods=['POST'])
@jwt_required()
def query_candidates():
    data = request.get_json()
    query = (data.get('query') or '').strip()
    if not query:
        return jsonify({'error':'Query is required'}), 400

    filters = parse_recruiter_query(query)
    all_scores = (CandidateScore.query
                  .join(Candidate)
                  .order_by(CandidateScore.final_score.desc())
                  .limit(200).all())

    results = []
    for score in all_scores:
        cand = score.candidate
        if not cand:
            continue
        cand_skills_lower = [s.lower() for s in json.loads(cand.skills or '[]')]
        req_skills = [s.lower() for s in (filters.get('skills') or [])]
        if req_skills:
            if not any(rs in cs or cs in rs for rs in req_skills for cs in cand_skills_lower):
                continue
        if (cand.years_of_experience or 0) < (filters.get('min_experience') or 0):
            continue
        if score.final_score < (filters.get('min_score') or 0):
            continue
        results.append(score.to_dict())

    limit = min(int(filters.get('limit') or 10), 50)
    results = results[:limit]
    message = generate_chat_response(query, results, filters)
    return jsonify({'query':query,'filters':filters,'message':message,'results':results,'count':len(results)}), 200

@chat_bp.route('/suggest', methods=['GET'])
@jwt_required()
def suggest():
    return jsonify({'suggestions':[
        "Show top 10 Python candidates",
        "Candidates with Machine Learning experience",
        "Best Data Science candidates",
        "Find React developers with TypeScript skills",
        "Candidates with 5+ years experience",
        "Show AWS certified candidates",
        "Top NLP and deep learning engineers",
        "Full stack developers with Node.js"
    ]}), 200
