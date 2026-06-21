# Database Setup File
# Creates the SQLAlchemy instance that all models use

from flask_sqlalchemy import SQLAlchemy

# Create SQLAlchemy instance
# This 'db' object is imported in models and routes to interact with the database
db = SQLAlchemy()