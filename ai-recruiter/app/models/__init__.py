from app import db
from datetime import datetime
import json


class User(db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    role = db.Column(db.String(20), default='recruiter')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {'id':self.id,'email':self.email,'name':self.name,'role':self.role,'created_at':self.created_at.isoformat()}


class Job(db.Model):
    __tablename__ = 'jobs'
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    department = db.Column(db.String(100), default='')
    description = db.Column(db.Text, nullable=False)
    required_skills = db.Column(db.Text, default='[]')
    preferred_skills = db.Column(db.Text, default='[]')
    experience_years = db.Column(db.Integer, default=0)
    education_level = db.Column(db.String(50), default="Bachelor's")
    location = db.Column(db.String(100), default='')
    job_type = db.Column(db.String(50), default='Full-time')
    status = db.Column(db.String(20), default='active')
    structured_requirements = db.Column(db.Text, default='{}')
    embedding = db.Column(db.Text, default='[]')
    created_by = db.Column(db.Integer, db.ForeignKey('users.id'))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    scores = db.relationship('CandidateScore', backref='job', lazy=True, cascade='all, delete-orphan')

    def to_dict(self):
        return {
            'id':self.id,'title':self.title,'department':self.department,
            'description':self.description,
            'required_skills':json.loads(self.required_skills or '[]'),
            'preferred_skills':json.loads(self.preferred_skills or '[]'),
            'experience_years':self.experience_years,'education_level':self.education_level,
            'location':self.location,'job_type':self.job_type,'status':self.status,
            'created_at':self.created_at.isoformat()
        }


class Candidate(db.Model):
    __tablename__ = 'candidates'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), default='')
    email = db.Column(db.String(120), default='')
    phone = db.Column(db.String(20), default='')
    location = db.Column(db.String(100), default='')
    skills = db.Column(db.Text, default='[]')
    education = db.Column(db.Text, default='[]')
    experience = db.Column(db.Text, default='[]')
    projects = db.Column(db.Text, default='[]')
    certifications = db.Column(db.Text, default='[]')
    achievements = db.Column(db.Text, default='[]')
    summary = db.Column(db.Text, default='')
    years_of_experience = db.Column(db.Float, default=0)
    embedding = db.Column(db.Text, default='[]')
    resume_path = db.Column(db.String(255), default='')
    resume_text = db.Column(db.Text, default='')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    scores = db.relationship('CandidateScore', backref='candidate', lazy=True, cascade='all, delete-orphan')

    def to_dict(self):
        return {
            'id':self.id,'name':self.name,'email':self.email,'phone':self.phone,
            'location':self.location,
            'skills':json.loads(self.skills or '[]'),
            'education':json.loads(self.education or '[]'),
            'experience':json.loads(self.experience or '[]'),
            'projects':json.loads(self.projects or '[]'),
            'certifications':json.loads(self.certifications or '[]'),
            'achievements':json.loads(self.achievements or '[]'),
            'summary':self.summary,'years_of_experience':self.years_of_experience,
            'resume_path':self.resume_path,'created_at':self.created_at.isoformat()
        }


class CandidateScore(db.Model):
    __tablename__ = 'candidate_scores'
    id = db.Column(db.Integer, primary_key=True)
    candidate_id = db.Column(db.Integer, db.ForeignKey('candidates.id'), nullable=False)
    job_id = db.Column(db.Integer, db.ForeignKey('jobs.id'), nullable=False)
    semantic_score = db.Column(db.Float, default=0)
    skills_score = db.Column(db.Float, default=0)
    experience_score = db.Column(db.Float, default=0)
    education_score = db.Column(db.Float, default=0)
    behavioral_score = db.Column(db.Float, default=0)
    final_score = db.Column(db.Float, default=0)
    rank = db.Column(db.Integer, default=0)
    explanation = db.Column(db.Text, default='{}')
    behavioral_indicators = db.Column(db.Text, default='{}')
    status = db.Column(db.String(30), default='new')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        c = self.candidate
        return {
            'id':self.id,'candidate_id':self.candidate_id,'job_id':self.job_id,
            'candidate_name':c.name if c else '','candidate_email':c.email if c else '',
            'skills':json.loads(c.skills or '[]') if c else [],
            'years_of_experience':c.years_of_experience if c else 0,
            'semantic_score':round(self.semantic_score,1),
            'skills_score':round(self.skills_score,1),
            'experience_score':round(self.experience_score,1),
            'education_score':round(self.education_score,1),
            'behavioral_score':round(self.behavioral_score,1),
            'final_score':round(self.final_score,1),
            'rank':self.rank,
            'explanation':json.loads(self.explanation or '{}'),
            'behavioral_indicators':json.loads(self.behavioral_indicators or '{}'),
            'status':self.status,'created_at':self.created_at.isoformat()
        }


class InterviewQuestion(db.Model):
    __tablename__ = 'interview_questions'
    id = db.Column(db.Integer, primary_key=True)
    candidate_id = db.Column(db.Integer, db.ForeignKey('candidates.id'))
    job_id = db.Column(db.Integer, db.ForeignKey('jobs.id'))
    technical_questions = db.Column(db.Text, default='[]')
    behavioral_questions = db.Column(db.Text, default='[]')
    role_questions = db.Column(db.Text, default='[]')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id':self.id,'candidate_id':self.candidate_id,'job_id':self.job_id,
            'technical_questions':json.loads(self.technical_questions or '[]'),
            'behavioral_questions':json.loads(self.behavioral_questions or '[]'),
            'role_questions':json.loads(self.role_questions or '[]'),
            'created_at':self.created_at.isoformat()
        }
