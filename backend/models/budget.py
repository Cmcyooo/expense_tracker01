# Budget Model
# Defines the Budgets table for spending limits

from models.database import db
from datetime import datetime

class Budget(db.Model):
    """
    Budget database model
    Represents spending limits per category per month
    """
    
    __tablename__ = 'budgets'
    
    # Columns
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)  # Which user
    category_id = db.Column(db.Integer, db.ForeignKey('categories.id'))  # Which category
    limit = db.Column(db.Float, nullable=False)  # Max amount to spend (e.g., 5000)
    month = db.Column(db.Integer)  # 1-12
    year = db.Column(db.Integer)  # 2024, 2025, etc
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        """Convert budget to dictionary"""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'category_id': self.category_id,
            'limit': round(self.limit, 2),
            'month': self.month,
            'year': self.year,
            'created_at': self.created_at.isoformat()
        }