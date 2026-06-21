# Expenses Routes
# Handles expense CRUD operations and analytics

from flask import Blueprint, request, jsonify
from models.expense import Expense
from models.category import Category
from models.user import User
from models.database import db
from config import Config
import jwt
from functools import wraps
from datetime import datetime
from sqlalchemy import func, extract

# Create Blueprint
expenses_bp = Blueprint('expenses', __name__, url_prefix='/api/expenses')

# Decorator to check if user is logged in (has valid JWT token)
def token_required(f):
    """
    Decorator that checks for valid JWT token in Authorization header
    If valid, extracts user_id and passes it to the route function
    """
    @wraps(f)
    def decorated(*args, **kwargs):
        token = None
        
        # Check if token is in Authorization header
        if 'Authorization' in request.headers:
            auth_header = request.headers['Authorization']
            try:
                # Format: "Bearer token_here"
                token = auth_header.split(' ')[1]
            except IndexError:
                return jsonify({'error': 'Invalid authorization header format'}), 401
        
        if not token:
            return jsonify({'error': 'Token is missing'}), 401
        
        try:
            # Decode and verify the token
            data = jwt.decode(token, Config.JWT_SECRET, algorithms=['HS256'])
            user_id = data['user_id']
            
            # Check if user exists
            user = User.query.get(user_id)
            if not user:
                return jsonify({'error': 'User not found'}), 401
            
        except jwt.ExpiredSignatureError:
            return jsonify({'error': 'Token has expired'}), 401
        except jwt.InvalidTokenError:
            return jsonify({'error': 'Invalid token'}), 401
        
        # Pass user_id to the route function
        return f(user_id, *args, **kwargs)
    
    return decorated


@expenses_bp.route('', methods=['GET'])
@token_required
def get_expenses(user_id):
    """
    Get all expenses for the logged-in user
    
    Optional query parameters:
    - limit: number of expenses to return (default 50)
    - offset: skip first N expenses (for pagination)
    - category_id: filter by category
    
    Returns:
    [
        {
            "id": 1,
            "amount": 500.50,
            "category_name": "Food",
            "description": "Lunch",
            "date": "2024-01-15T12:30:00"
        },
        ...
    ]
    """
    
    # Get query parameters
    limit = request.args.get('limit', 50, type=int)
    offset = request.args.get('offset', 0, type=int)
    category_id = request.args.get('category_id', type=int)
    
    # Start building the query
    query = Expense.query.filter_by(user_id=user_id)
    
    # Filter by category if provided
    if category_id:
        query = query.filter_by(category_id=category_id)
    
    # Sort by date (newest first)
    query = query.order_by(Expense.date.desc())
    
    # Apply limit and offset
    expenses = query.limit(limit).offset(offset).all()
    
    # Convert to list of dictionaries
    return jsonify([exp.to_dict() for exp in expenses]), 200


@expenses_bp.route('', methods=['POST'])
@token_required
def add_expense(user_id):
    """
    Create a new expense
    
    Expected JSON body:
    {
        "amount": 500.50,
        "category_id": 1,
        "description": "Lunch at cafe",
        "date": "2024-01-15T12:30:00"  (optional, defaults to now)
    }
    
    Returns:
    {
        "id": 1,
        "amount": 500.50,
        "category_id": 1,
        "message": "Expense added successfully"
    }
    """
    
    data = request.get_json()
    
    # Validate required fields
    if not data or not data.get('amount') or not data.get('category_id'):
        return jsonify({'error': 'Missing required fields: amount, category_id'}), 400
    
    # Validate category exists
    category = Category.query.get(data['category_id'])
    if not category:
        return jsonify({'error': 'Category not found'}), 404
    
    # Parse date if provided, otherwise use current time
    try:
        expense_date = datetime.fromisoformat(data.get('date')) if data.get('date') else datetime.utcnow()
    except ValueError:
        return jsonify({'error': 'Invalid date format. Use ISO format: YYYY-MM-DDTHH:MM:SS'}), 400
    
    # Create new expense
    expense = Expense(
        user_id=user_id,
        category_id=data['category_id'],
        amount=data['amount'],
        description=data.get('description', ''),
        date=expense_date
    )
    
    db.session.add(expense)
    db.session.commit()
    
    return jsonify({
        'id': expense.id,
        'amount': expense.amount,
        'category_id': expense.category_id,
        'message': 'Expense added successfully'
    }), 201


@expenses_bp.route('/<int:id>', methods=['GET'])
@token_required
def get_expense(user_id, id):
    """Get a single expense by ID"""
    
    expense = Expense.query.filter_by(id=id, user_id=user_id).first()
    
    if not expense:
        return jsonify({'error': 'Expense not found'}), 404
    
    return jsonify(expense.to_dict()), 200


@expenses_bp.route('/<int:id>', methods=['DELETE'])
@token_required
def delete_expense(user_id, id):
    """Delete an expense (only if it belongs to the user)"""
    
    expense = Expense.query.filter_by(id=id, user_id=user_id).first()
    
    if not expense:
        return jsonify({'error': 'Expense not found'}), 404
    
    db.session.delete(expense)
    db.session.commit()
    
    return jsonify({'message': 'Expense deleted successfully'}), 200


@expenses_bp.route('/stats', methods=['GET'])
@token_required
def get_stats(user_id):
    """
    Get spending statistics for the current month
    
    Returns:
    {
        "total": 8450.00,
        "by_category": {
            "Food": 2100.00,
            "Transport": 1200.00,
            "Entertainment": 2150.00
        },
        "month": 1,
        "year": 2024
    }
    """
    
    now = datetime.utcnow()
    month = now.month
    year = now.year
    
    # Total spending for the month
    total = db.session.query(func.sum(Expense.amount)).filter(
        Expense.user_id == user_id,
        extract('month', Expense.date) == month,
        extract('year', Expense.date) == year
    ).scalar() or 0
    
    # Breakdown by category
    by_category_data = db.session.query(
        Category.name,
        func.sum(Expense.amount)
    ).join(Expense).filter(
        Expense.user_id == user_id,
        extract('month', Expense.date) == month,
        extract('year', Expense.date) == year
    ).group_by(Category.name).all()
    
    # Convert to dictionary
    by_category = {}
    for category_name, amount in by_category_data:
        if category_name:
            by_category[category_name] = round(amount, 2)
    
    return jsonify({
        'total': round(total, 2),
        'by_category': by_category,
        'month': month,
        'year': year
    }), 200