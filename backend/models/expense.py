# Expense Model
# Defines the Expenses table

from models.database import db
from datetime import datetime

class Expense(db.Model):
    """
    Expense database model
    Represents a spending transaction
    """
    
    __tablename__ = 'expenses'
    
    # Columns
    id = db.Column(db.Integer, primary_key=True)  # Unique expense ID
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)  # Which user owns this
    category_id = db.Column(db.Integer, db.ForeignKey('categories.id'))  # Which category
    amount = db.Column(db.Float, nullable=False)  # Amount spent (e.g., 500.50)
    description = db.Column(db.String(255))  # What was bought (e.g., "Lunch at cafe")
    date = db.Column(db.DateTime, default=datetime.utcnow)  # When it was spent
    created_at = db.Column(db.DateTime, default=datetime.utcnow)  # When record was created
    
    # Relationships
    category = db.relationship('Category', backref='expenses')
    
    def to_dict(self):
        """Convert expense to dictionary for JSON response"""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'category_id': self.category_id,
            'category_name': self.category.name if self.category else None,
            'amount': round(self.amount, 2),
            'description': self.description,
            'date': self.date.isoformat(),
            'created_at': self.created_at.isoformat()
        }