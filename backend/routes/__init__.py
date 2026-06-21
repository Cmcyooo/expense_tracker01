# Routes Package Initialization
# Makes all route blueprints available

from routes.auth import auth_bp
from routes.expenses import expenses_bp
from routes.budgets import budgets_bp

__all__ = ['auth_bp', 'expenses_bp', 'budgets_bp']