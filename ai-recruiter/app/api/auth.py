from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity, set_access_cookies, unset_jwt_cookies
from app import db, bcrypt
from app.models import User
from datetime import timedelta

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/register', methods=['POST'])
def register():
    data = request.get_json()
    if not data or not all(k in data for k in ['email','password','name']):
        return jsonify({'error':'Missing required fields'}), 400
    if User.query.filter_by(email=data['email']).first():
        return jsonify({'error':'Email already registered'}), 409
    hashed = bcrypt.generate_password_hash(data['password']).decode('utf-8')
    user = User(email=data['email'], password_hash=hashed, name=data['name'], role=data.get('role','recruiter'))
    db.session.add(user)
    db.session.commit()
    token = create_access_token(identity=str(user.id), expires_delta=timedelta(days=30))
    resp = jsonify({'message':'Registered successfully','user':user.to_dict(),'token':token})
    set_access_cookies(resp, token)
    return resp, 201

@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    if not data:
        return jsonify({'error':'No data provided'}), 400
    user = User.query.filter_by(email=data.get('email','')).first()
    if not user or not bcrypt.check_password_hash(user.password_hash, data.get('password','')):
        return jsonify({'error':'Invalid email or password'}), 401
    token = create_access_token(identity=str(user.id), expires_delta=timedelta(days=30))
    resp = jsonify({'message':'Login successful','user':user.to_dict(),'token':token})
    set_access_cookies(resp, token)
    return resp, 200

@auth_bp.route('/logout', methods=['POST'])
def logout():
    resp = jsonify({'message':'Logged out'})
    unset_jwt_cookies(resp)
    return resp, 200

@auth_bp.route('/me', methods=['GET'])
@jwt_required()
def me():
    user = User.query.get(int(get_jwt_identity()))
    if not user:
        return jsonify({'error':'User not found'}), 404
    return jsonify(user.to_dict()), 200
