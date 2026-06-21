# Category Model
# Defines the Categories table for expense categorization

from models.database import db

class Category(db.Model):
    """
    Category database model
    Represents expense categories like Food, Transport, Entertainment
    """
    
    __tablename__ = 'categories'
    
    # Columns
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), nullable=False, unique=True)  # Food, Transport, etc
    color = db.Column(db.String(7), default='#3B82F6')  # Hex color code for charts
    icon = db.Column(db.String(50))  # Optional icon name
    
    def to_dict(self):
        """Convert category to dictionary"""
        return {
            'id': self.id,
            'name': self.name,
            'color': self.color,
            'icon': self.icon
        }