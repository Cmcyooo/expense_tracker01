# Main Flask Application Entry Point
# This file initializes the Flask app, sets up the database, and registers all routes

from flask import Flask, jsonify
from flask_cors import CORS
from config import Config
from models.database import db
from datetime import datetime

# Create Flask app instance
app = Flask(__name__)

# Load configuration from config.py
app.config.from_object(Config)

# Enable CORS (Cross-Origin Resource Sharing)
# This allows the frontend (running on a different port) to make requests to the backend
CORS(app)

# Initialize the database with the Flask app
db.init_app(app)

# Import route blueprints
# These are imported AFTER app creation to avoid circular imports
from routes.auth import auth_bp
from routes.expenses import expenses_bp
from routes.budgets import budgets_bp

# Register all route blueprints
# This makes all the routes in those files available
app.register_blueprint(auth_bp)
app.register_blueprint(expenses_bp)
app.register_blueprint(budgets_bp)

# Health check endpoint (test if server is running)
@app.route('/api/health', methods=['GET'])
def health_check():
    return jsonify({
        'status': 'ok',
        'timestamp': datetime.utcnow().isoformat(),
        'message': 'Server is running'
    }), 200

# Error handler for 404 (not found)
@app.errorhandler(404)
def not_found(error):
    return jsonify({
        'error': 'Resource not found',
        'message': 'The requested endpoint does not exist'
    }), 404

# Error handler for 500 (server error)
@app.errorhandler(500)
def internal_error(error):
    db.session.rollback()  # Rollback any failed database transaction
    return jsonify({
        'error': 'Internal server error',
        'message': 'Something went wrong on the server'
    }), 500

# Create database tables on startup
# This runs when the app starts
with app.app_context():
    db.create_all()
    print("✅ Database tables created/verified")

# Main entry point
if __name__ == '__main__':
    # Start the Flask development server
    # debug=True: automatically reload on code changes
    # port=5000: runs on http://localhost:5000
    app.run(debug=True, port=5000)