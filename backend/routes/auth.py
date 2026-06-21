# Authentication Routes
# Handles user signup and login

from flask import Blueprint, request, jsonify
from models.user import User
from models.database import db
from config import Config
import jwt
from datetime import datetime, timedelta

# Create a Blueprint (a way to organize routes)
# url_prefix='/api/auth' means all routes here start with /api/auth
auth_bp = Blueprint('auth', __name__, url_prefix='/api/auth')

@auth_bp.route('/signup', methods=['POST'])
def signup():
    """
    Create a new user account
    
    Expected JSON body:
    {
        "email": "user@example.com",
        "username": "john_doe",
        "password": "securepassword123"
    }
    
    Returns:
    {
        "token": "jwt_token_here",
        "user_id": 1,
        "message": "Account created successfully"
    }
    """
    
    # Get data from request
    data = request.get_json()
    
    # Validate that all required fields are present
    if not data or not data.get('email') or not data.get('username') or not data.get('password'):
        return jsonify({'error': 'Missing required fields: email, username, password'}), 400
    
    # Check if email already exists
    if User.query.filter_by(email=data['email']).first():
        return jsonify({'error': 'Email already registered'}), 400
    
    # Check if username already exists
    if User.query.filter_by(username=data['username']).first():
        return jsonify({'error': 'Username already taken'}), 400
    
    # Create new user
    user = User(
        email=data['email'],
        username=data['username']
    )
    
    # Hash and store the password
    user.set_password(data['password'])
    
    # Save to database
    db.session.add(user)
    db.session.commit()
    
    # Generate JWT token
    token = jwt.encode(
        {
            'user_id': user.id,
            'exp': datetime.utcnow() + timedelta(hours=Config.JWT_EXPIRATION_HOURS)
        },
        Config.JWT_SECRET,
        algorithm='HS256'
    )
    
    return jsonify({
        'token': token,
        'user_id': user.id,
        'message': 'Account created successfully'
    }), 201


@auth_bp.route('/login', methods=['POST'])
def login():
    """
    Log in a user with email and password
    
    Expected JSON body:
    {
        "email": "user@example.com",
        "password": "securepassword123"
    }
    
    Returns:
    {
        "token": "jwt_token_here",
        "user_id": 1,
        "message": "Login successful"
    }
    """
    
    # Get data from request
    data = request.get_json()
    
    # Validate required fields
    if not data or not data.get('email') or not data.get('password'):
        return jsonify({'error': 'Missing email or password'}), 400
    
    # Find user by email
    user = User.query.filter_by(email=data['email']).first()
    
    # Check if user exists AND password is correct
    if not user or not user.check_password(data['password']):
        return jsonify({'error': 'Invalid email or password'}), 401
    
    # Generate JWT token
    token = jwt.encode(
        {
            'user_id': user.id,
            'exp': datetime.utcnow() + timedelta(hours=Config.JWT_EXPIRATION_HOURS)
        },
        Config.JWT_SECRET,
        algorithm='HS256'
    )
    
    return jsonify({
        'token': token,
        'user_id': user.id,
        'message': 'Login successful'
    }), 200