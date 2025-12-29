"""Reading and progress tracking API endpoints."""

from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.services.reading_service import ReadingService
from app.utils.exceptions import AppException
from app.utils.logger import get_logger

logger = get_logger(__name__)

reading_bp = Blueprint("reading", __name__, url_prefix="/api/reading")


@reading_bp.route("/progress/<book_id>", methods=["GET"])
@jwt_required()
def get_reading_progress(book_id):
    """Get reading progress for a book.
    
    Returns:
        Reading progress details
    """
    try:
        user_id = get_jwt_identity()
        progress = ReadingService.get_or_create_reading_progress(user_id, book_id)
        
        return jsonify(progress.to_dict()), 200
    
    except AppException as e:
        return jsonify(e.to_dict()), e.status_code
    except Exception as e:
        logger.error(f"Error getting reading progress: {str(e)}")
        return jsonify({"error": "Failed to get progress"}), 500


@reading_bp.route("/progress/<book_id>", methods=["POST"])
@jwt_required()
def update_reading_progress(book_id):
    """Update reading progress for a book.
    
    Expected JSON:
        {
            "page": 150
        }
    
    Returns:
        Updated progress
    """
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        
        if "page" not in data:
            return jsonify({"error": "Page number is required"}), 400
        
        progress = ReadingService.update_reading_progress(
            user_id=user_id,
            book_id=book_id,
            page=data["page"],
        )
        
        return jsonify({
            "message": "Progress updated successfully",
            "progress": progress.to_dict(),
        }), 200
    
    except AppException as e:
        return jsonify(e.to_dict()), e.status_code
    except Exception as e:
        logger.error(f"Error updating progress: {str(e)}")
        return jsonify({"error": "Failed to update progress"}), 500


@reading_bp.route("/bookmarks/<book_id>", methods=["GET"])
@jwt_required()
def get_bookmarks(book_id):
    """Get all bookmarks for a book.
    
    Returns:
        List of bookmarks
    """
    try:
        user_id = get_jwt_identity()
        bookmarks = ReadingService.get_bookmarks(user_id, book_id)
        
        return jsonify({
            "bookmarks": [bookmark.to_dict() for bookmark in bookmarks],
        }), 200
    
    except Exception as e:
        logger.error(f"Error getting bookmarks: {str(e)}")
        return jsonify({"error": "Failed to get bookmarks"}), 500


@reading_bp.route("/bookmarks/<book_id>", methods=["POST"])
@jwt_required()
def add_bookmark(book_id):
    """Add a bookmark to a book.
    
    Expected JSON:
        {
            "page": 125,
            "note": "Important passage about..."
        }
    
    Returns:
        Created bookmark
    """
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        
        if "page" not in data:
            return jsonify({"error": "Page number is required"}), 400
        
        bookmark = ReadingService.add_bookmark(
            user_id=user_id,
            book_id=book_id,
            page_number=data["page"],
            note=data.get("note", ""),
        )
        
        return jsonify({
            "message": "Bookmark added successfully",
            "bookmark": bookmark.to_dict(),
        }), 201
    
    except AppException as e:
        return jsonify(e.to_dict()), e.status_code
    except Exception as e:
        logger.error(f"Error adding bookmark: {str(e)}")
        return jsonify({"error": "Failed to add bookmark"}), 500


@reading_bp.route("/history", methods=["GET"])
@jwt_required()
def get_reading_history():
    """Get user's reading history.
    
    Query parameters:
        page: Page number (default: 1)
        per_page: Results per page (default: 20)
    
    Returns:
        Reading history
    """
    try:
        user_id = get_jwt_identity()
        page = request.args.get("page", 1, type=int)
        per_page = request.args.get("per_page", 20, type=int)
        
        history = ReadingService.get_reading_history(user_id, page, per_page)
        return jsonify(history), 200
    
    except Exception as e:
        logger.error(f"Error getting reading history: {str(e)}")
        return jsonify({"error": "Failed to get history"}), 500


@reading_bp.route("/lists", methods=["GET"])
@jwt_required()
def get_reading_lists():
    """Get user's reading lists.
    
    Returns:
        User's reading lists
    """
    try:
        from app.models.reading import ReadingList
        
        user_id = get_jwt_identity()
        lists = ReadingList.query.filter_by(user_id=user_id).all()
        
        return jsonify({
            "lists": [
                {
                    **lst.to_dict(),
                    "book_count": len(lst.books),
                }
                for lst in lists
            ],
        }), 200
    
    except Exception as e:
        logger.error(f"Error getting reading lists: {str(e)}")
        return jsonify({"error": "Failed to get lists"}), 500


@reading_bp.route("/lists", methods=["POST"])
@jwt_required()
def create_reading_list():
    """Create a new reading list.
    
    Expected JSON:
        {
            "name": "Sci-Fi Favorites",
            "description": "My favorite science fiction books",
            "is_public": false
        }
    
    Returns:
        Created reading list
    """
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        
        if not data.get("name"):
            return jsonify({"error": "List name is required"}), 400
        
        reading_list = ReadingService.create_reading_list(
            user_id=user_id,
            name=data["name"],
            description=data.get("description", ""),
            is_public=data.get("is_public", False),
        )
        
        return jsonify({
            "message": "Reading list created successfully",
            "list": reading_list.to_dict(),
        }), 201
    
    except AppException as e:
        return jsonify(e.to_dict()), e.status_code
    except Exception as e:
        logger.error(f"Error creating reading list: {str(e)}")
        return jsonify({"error": "Failed to create list"}), 500


@reading_bp.route("/lists/<list_id>/books/<book_id>", methods=["POST"])
@jwt_required()
def add_book_to_list(list_id, book_id):
    """Add a book to a reading list.
    
    Returns:
        Updated reading list
    """
    try:
        user_id = get_jwt_identity()
        
        reading_list = ReadingService.add_book_to_list(user_id, list_id, book_id)
        
        return jsonify({
            "message": "Book added to list successfully",
            "list": reading_list.to_dict(),
        }), 200
    
    except AppException as e:
        return jsonify(e.to_dict()), e.status_code
    except Exception as e:
        logger.error(f"Error adding book to list: {str(e)}")
        return jsonify({"error": "Failed to add book"}), 500


@reading_bp.route("/lists/<list_id>/books/<book_id>", methods=["DELETE"])
@jwt_required()
def remove_book_from_list(list_id, book_id):
    """Remove a book from a reading list.
    
    Returns:
        Updated reading list
    """
    try:
        user_id = get_jwt_identity()
        
        reading_list = ReadingService.remove_book_from_list(user_id, list_id, book_id)
        
        return jsonify({
            "message": "Book removed from list successfully",
            "list": reading_list.to_dict(),
        }), 200
    
    except AppException as e:
        return jsonify(e.to_dict()), e.status_code
    except Exception as e:
        logger.error(f"Error removing book: {str(e)}")
        return jsonify({"error": "Failed to remove book"}), 500
