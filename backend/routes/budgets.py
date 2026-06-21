# Budgets Routes
# Handles budget CRUD operations and alert checks

from flask import Blueprint, request, jsonify
from models.budget import Budget
from models.expense import Expense
from models.category import Category
from models.database import db
from config import Config
import jwt
from functools import wraps
from datetime import datetime
from sqlalchemy import func, extract

# Create Blueprint
budgets_bp = Blueprint('budgets', __name__, url_prefix='/api/budgets')

# Reuse the token_required decorator from expenses.py
def token_required(f):
    """Decorator to check if user is logged in"""
    @wraps(f)
    def decorated(*args, **kwargs):
        token = None
        
        if 'Authorization' in request.headers:
            auth_header = request.headers['Authorization']
            try:
                token = auth_header.split(' ')[1]
            except IndexError:
                return jsonify({'error': 'Invalid authorization header format'}), 401
        
        if not token:
            return jsonify({'error': 'Token is missing'}), 401
        
        try:
            data = jwt.decode(token, Config.JWT_SECRET, algorithms=['HS256'])
            user_id = data['user_id']
        except jwt.ExpiredSignatureError:
            return jsonify({'error': 'Token has expired'}), 401
        except jwt.InvalidTokenError:
            return jsonify({'error': 'Invalid token'}), 401
        
        return f(user_id, *args, **kwargs)
    
    return decorated


@budgets_bp.route('', methods=['POST'])
@token_required
def create_budget(user_id):
    """
    Create a budget limit for a category
    
    Expected JSON body:
    {
        "category_id": 1,
        "limit": 5000.00,
        "month": 1,  (1-12, optional - defaults to current month)
        "year": 2024  (optional - defaults to current year)
    }
    """
    
    data = request.get_json()
    
    if not data or not data.get('category_id') or not data.get('limit'):
        return jsonify({'error': 'Missing required fields: category_id, limit'}), 400
    
    # Validate category exists
    category = Category.query.get(data['category_id'])
    if not category:
        return jsonify({'error': 'Category not found'}), 404
    
    now = datetime.utcnow()
    month = data.get('month', now.month)
    year = data.get('year', now.year)
    
    # Check if budget already exists for this category/month/year
    existing = Budget.query.filter_by(
        user_id=user_id,
        category_id=data['category_id'],
        month=month,
        year=year
    ).first()
    
    if existing:
        return jsonify({'error': 'Budget already exists for this category and month'}), 400
    
    budget = Budget(
        user_id=user_id,
        category_id=data['category_id'],
        limit=data['limit'],
        month=month,
        year=year
    )
    
    db.session.add(budget)
    db.session.commit()
    
    return jsonify({
        'id': budget.id,
        'category_id': budget.category_id,
        'limit': budget.limit,
        'message': 'Budget created successfully'
    }), 201


@budgets_bp.route('', methods=['GET'])
@token_required
def get_budgets(user_id):
    """Get all budgets for the logged-in user"""
    
    month = request.args.get('month', type=int)
    year = request.args.get('year', type=int)
    
    query = Budget.query.filter_by(user_id=user_id)
    
    if month:
        query = query.filter_by(month=month)
    if year:
        query = query.filter_by(year=year)
    
    budgets = query.all()
    
    return jsonify([budget.to_dict() for budget in budgets]), 200


@budgets_bp.route('/alerts', methods=['GET'])
@token_required
def check_alerts(user_id):
    """
    Check which budgets have been exceeded
    
    Returns alerts for budgets that are:
    - Exceeded (>100%)
    - Nearly exceeded (>=80%)
    """
    
    now = datetime.utcnow()
    month = now.month
    year = now.year
    
    # Get all budgets for current month
    budgets = Budget.query.filter_by(
        user_id=user_id,
        month=month,
        year=year
    ).all()
    
    alerts = []
    
    for budget in budgets:
        # Calculate total spent in this category this month
        spent = db.session.query(func.sum(Expense.amount)).filter(
            Expense.user_id == user_id,
            Expense.category_id == budget.category_id,
            extract('month', Expense.date) == month,
            extract('year', Expense.date) == year
        ).scalar() or 0
        
        # Calculate percentage of budget used
        percentage = (spent / budget.limit * 100) if budget.limit > 0 else 0
        
        # Create alert if exceeded or nearly exceeded
        if percentage >= 80:
            alerts.append({
                'budget_id': budget.id,
                'category_id': budget.category_id,
                'category_name': budget.category.name if budget.category else None,
                'limit': round(budget.limit, 2),
                'spent': round(spent, 2),
                'percentage': round(percentage, 1),
                'severity': 'danger' if percentage >= 100 else 'warning',
                'message': f"{'Budget exceeded' if percentage >= 100 else 'Budget warning'}: {percentage:.1f}% of ₹{budget.limit:.2f} used for {budget.category.name if budget.category else 'Unknown'}"
            })
    
    return jsonify({'alerts': alerts}), 200


@budgets_bp.route('/<int:id>', methods=['DELETE'])
@token_required
def delete_budget(user_id, id):
    """Delete a budget"""
    
    budget = Budget.query.filter_by(id=id, user_id=user_id).first()
    
    if not budget:
        return jsonify({'error': 'Budget not found'}), 404
    
    db.session.delete(budget)
    db.session.commit()
    
    return jsonify({'message': 'Budget deleted successfully'}), 200