# User Model
# Defines the User table and password security methods

from models.database import db
from datetime import datetime
import bcrypt

class User(db.Model):
    """
    User database model
    Represents a user account in the system
    """
    
    __tablename__ = 'users'  # Database table name
    
    # Columns (fields)
    id = db.Column(db.Integer, primary_key=True)  # Unique user ID (auto-incremented)
    email = db.Column(db.String(120), unique=True, nullable=False)  # Email (must be unique)
    username = db.Column(db.String(80), unique=True, nullable=False)  # Username (must be unique)
    password_hash = db.Column(db.String(255), nullable=False)  # Hashed password (NOT plain text!)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)  # Account creation time
    
    # Relationships (connections to other tables)
    # One user has many expenses
    expenses = db.relationship(
        'Expense',
        backref='user',  # Access user from expense: expense.user
        lazy=True,
        cascade='all, delete-orphan'  # Delete expenses when user is deleted
    )
    
    # One user can have many budgets
    budgets = db.relationship(
        'Budget',
        backref='user',
        lazy=True,
        cascade='all, delete-orphan'
    )
    
    def set_password(self, password):
        """
        Hash and store the password securely
        
        Why hash? If database is hacked, passwords are still protected.
        
        Args:
            password (str): Plain text password from user
        """
        # bcrypt: generates a random salt and hashes the password
        # .encode(): convert string to bytes
        # .decode(): convert bytes back to string for storage
        salt = bcrypt.gensalt(rounds=10)  # 10 rounds = strong security
        self.password_hash = bcrypt.hashpw(password.encode(), salt).decode()
    
    def check_password(self, password):
        """
        Verify that a plain text password matches the stored hash
        
        Args:
            password (str): Plain text password from user (login attempt)
        
        Returns:
            bool: True if password matches, False otherwise
        """
        return bcrypt.checkpw(password.encode(), self.password_hash.encode())
    
    def to_dict(self):
        """
        Convert user object to dictionary (for JSON response)
        
        Returns:
            dict: User data without password
        """
        return {
            'id': self.id,
            'email': self.email,
            'username': self.username,
            'created_at': self.created_at.isoformat()
        }