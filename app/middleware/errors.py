"""Error handling middleware."""

from flask import jsonify, request
from app.utils.exceptions import AppException
from app.utils.logger import get_logger
from werkzeug.exceptions import HTTPException
import traceback

logger = get_logger(__name__)


def register_error_handlers(app) -> None:
    """Register error handlers for Flask app.
    
    Args:
        app: Flask application instance
    """
    
    @app.errorhandler(AppException)
    def handle_app_exception(error):
        """Handle custom application exceptions."""
        logger.warning(f"Application error: {error.message}")
        response = jsonify(error.to_dict())
        response.status_code = error.status_code
        return response
    
    @app.errorhandler(HTTPException)
    def handle_http_exception(error):
        """Handle HTTP exceptions."""
        logger.warning(f"HTTP error {error.code}: {error.description}")
        response = jsonify({
            "error": error.description,
            "code": error.code,
        })
        response.status_code = error.code
        return response
    
    @app.errorhandler(404)
    def handle_not_found(error):
        """Handle 404 errors."""
        logger.info(f"404 Not Found: {request.path}")
        return jsonify({"error": "Resource not found"}), 404
    
    @app.errorhandler(405)
    def handle_method_not_allowed(error):
        """Handle 405 errors."""
        logger.info(f"405 Method Not Allowed: {request.method} {request.path}")
        return jsonify({"error": "Method not allowed"}), 405
    
    @app.errorhandler(500)
    def handle_internal_error(error):
        """Handle 500 errors."""
        logger.error(f"500 Internal Server Error: {str(error)}")
        logger.error(traceback.format_exc())
        return jsonify({"error": "Internal server error"}), 500
    
    @app.errorhandler(Exception)
    def handle_generic_exception(error):
        """Handle any unhandled exceptions."""
        logger.error(f"Unhandled exception: {str(error)}")
        logger.error(traceback.format_exc())
        return jsonify({"error": "An unexpected error occurred"}), 500
