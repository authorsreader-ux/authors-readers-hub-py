"""Main Flask application factory and initialization."""

from flask import Flask, jsonify
from flask_socketio import SocketIO, join_room
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from mongoengine import connect, disconnect
from app.middleware.errors import register_error_handlers
from app.utils.logger import setup_logging, get_logger
from config.config import get_config
import os

logger = get_logger(__name__)

# SocketIO instance (initialized with app in create_app)
socketio = SocketIO()


def create_app(config_env: str | None = None) -> Flask:
    """Application factory for Flask app.
    
    Args:
        config_env: Configuration environment (development, testing, production)
        
    Returns:
        Configured Flask application instance
    """
    app = Flask(__name__, template_folder="app/views/templates", static_folder="app/views/static")
    
    # Load configuration
    config = get_config(config_env)
    app.config.from_object(config)
    
    # Setup logging
    setup_logging(app)
    logger.info(f"Starting application in {config_env or 'development'} mode")
    
    # Initialize MongoDB connection
    try:
        disconnect()  # Disconnect any existing connections
        connect(
            db=app.config['MONGODB_DB_NAME'],
            host=app.config['MONGODB_URI']
        )
        logger.info(f"Connected to MongoDB: {app.config['MONGODB_DB_NAME']}")
    except Exception as e:
        logger.error(f"Failed to connect to MongoDB: {str(e)}")
        raise
    
    # Setup CORS
    CORS(app, resources={
        r"/api/*": {
            "origins": ["http://localhost:3000", "http://localhost:5000"],
            "methods": ["GET", "POST", "PUT", "DELETE", "OPTIONS"],
            "allow_headers": ["Content-Type", "Authorization"],
        }
    })
    
    # Setup JWT
    jwt = JWTManager(app)
    
    # Register error handlers
    register_error_handlers(app)
    
    # Register blueprints
    from app.controllers.auth_controller import auth_bp
    from app.controllers.book_controller import book_bp
    from app.controllers.reading_controller import reading_bp
    from app.controllers.community_controller import community_bp
    from app.controllers.reddit_controller import reddit_bp
    from app.views.routes import views_bp
    
    app.register_blueprint(auth_bp)
    app.register_blueprint(book_bp)
    app.register_blueprint(reading_bp)
    app.register_blueprint(community_bp)
    app.register_blueprint(reddit_bp)
    app.register_blueprint(views_bp)
    
    # Health check endpoint
    @app.route("/api/health", methods=["GET"])
    def health_check():
        """Health check endpoint."""
        return jsonify({
            "status": "healthy",
            "service": "eBook Hub API",
            "version": "1.0.0",
            "database": "MongoDB",
        }), 200
    
    # Root endpoint
    @app.route("/", methods=["GET"])
    def index():
        """API index endpoint."""
        return jsonify({
            "name": "eBook Hub API",
            "version": "1.0.0",
            "database": "MongoDB",
            "endpoints": {
                "auth": "/api/auth",
                "books": "/api/books",
                "reading": "/api/reading",
                "health": "/api/health",
            }
        }), 200
    
    logger.info("Application initialized successfully with MongoDB")
    # Initialize Socket.IO with the Flask app for real-time support
    try:
        socketio.init_app(app, cors_allowed_origins="*")
    except Exception:
        logger.exception('Failed to initialize Socket.IO with app')

    return app


# SocketIO event handlers
@socketio.on('join')
def _handle_join(data):
    try:
        user_id = data.get('user_id')
        if not user_id:
            return
        room = f'user_{user_id}'
        join_room(room)
        logger.info(f"Socket joined room: {room}")
    except Exception:
        logger.exception('Error in socket join')


if __name__ == "__main__":
    app = create_app()
    app.run(debug=True, host="0.0.0.0", port=5000)
