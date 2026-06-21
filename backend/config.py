# Configuration File
# Stores all Flask settings, database config, and secrets

import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class Config:
    """
    Main configuration class
    Flask uses these settings to configure the app
    """
    
    # Database Configuration
    # Using SQLite (simple file-based database, no server needed)
    # For production, change to PostgreSQL
    SQLALCHEMY_DATABASE_URI = os.getenv(
        'DATABASE_URL',
        'sqlite:///expenses.db'  # Default: creates expenses.db file in backend folder
    )
    
    # Don't emit SQLAlchemy event signals (performance improvement)
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Secret Key for encrypting sessions
    # Keep this SECRET - never share it!
    # Generate a random one using: python -c "import secrets; print(secrets.token_hex(32))"
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
    
    # JWT Secret Key for token-based authentication
    # Used to sign and verify JWT tokens
    JWT_SECRET = os.getenv('JWT_SECRET', 'jwt-secret-key-change-in-production')
    
    # JWT Token expiration time (in hours)
    JWT_EXPIRATION_HOURS = 7 * 24  # 7 days