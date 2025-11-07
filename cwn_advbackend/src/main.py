import os
import sys
# DON'T CHANGE THIS !!!
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from flask import Flask, send_from_directory, jsonify
from flask_cors import CORS
from src.models.user import db
from src.models.character import Character, CharacterRelationship
from src.models.feedback import ContentFeedback, FeedbackSummary, BetaTester, FeedbackAnalytics
from src.routes.feedback import feedback_bp
from src.routes.user import user_bp
from src.routes.characters import characters_bp
from src.routes.stories import stories_bp

app = Flask(__name__, static_folder=os.path.join(os.path.dirname(__file__), 'static'))
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'create-your-own-adventure-secret-key-2025')

# Enable CORS for all routes
CORS(app)

# Register blueprints
app.register_blueprint(user_bp, url_prefix='/api')
app.register_blueprint(characters_bp, url_prefix='/api')
app.register_blueprint(stories_bp, url_prefix='/api')
app.register_blueprint(feedback_bp, url_prefix='/api')

# Database configuration
app.config['SQLALCHEMY_DATABASE_URI'] = f"sqlite:///{os.path.join(os.path.dirname(__file__), 'database', 'app.db')}"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db.init_app(app)

# Create all database tables
with app.app_context():
    db.create_all()

# Health check endpoint
@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    try:
        # Test database connection
        db.session.execute('SELECT 1')
        db_status = 'connected'
    except Exception:
        db_status = 'disconnected'
    
    return jsonify({
        'status': 'healthy',
        'timestamp': '2025-06-29T10:00:00.000Z',
        'services': {
            'database': db_status,
            'huggingface': 'configured' if os.getenv('HUGGINGFACE_API_KEY') else 'not_configured',
            'elevenlabs': 'configured' if os.getenv('ELEVENLABS_API_KEY') else 'not_configured'
        }
    })

# API status endpoint
@app.route('/api/status', methods=['GET'])
def api_status():
    """API status and available endpoints"""
    return jsonify({
        'status': 'running',
        'message': 'Create Your Own Adventure API',
        'version': '2.0.0',
        'endpoints': {
            'characters': '/api/characters',
            'stories': '/api/stories',
            'health': '/api/health',
            'status': '/api/status'
        }
    })

@app.route('/', defaults={'path': ''})
@app.route('/<path:path>')
def serve(path):
    static_folder_path = app.static_folder
    if static_folder_path is None:
            return "Static folder not configured", 404

    if path != "" and os.path.exists(os.path.join(static_folder_path, path)):
        return send_from_directory(static_folder_path, path)
    else:
        index_path = os.path.join(static_folder_path, 'index.html')
        if os.path.exists(index_path):
            return send_from_directory(static_folder_path, 'index.html')
        else:
            return "index.html not found", 404


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
