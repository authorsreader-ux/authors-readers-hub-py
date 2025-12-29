"""Book and library API endpoints."""

from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.services.book_service import BookService, AuthorService, ReviewService
from app.middleware.auth import optional_user
from app.utils.exceptions import AppException
from app.utils.logger import get_logger
from app.models.book import Book, Author

logger = get_logger(__name__)

book_bp = Blueprint("books", __name__, url_prefix="/api/books")


@book_bp.route("/", methods=["GET"])
@optional_user
def list_books():
    """List all books with pagination.
    
    Query parameters:
        page: Page number (default: 1)
        per_page: Results per page (default: 20)
    
    Returns:
        Paginated list of books
    """
    try:
        page = request.args.get("page", 1, type=int)
        per_page = request.args.get("per_page", 20, type=int)
        
        query = Book.query.filter_by(is_published=True)
        paginated = query.paginate(page=page, per_page=per_page, error_out=False)
        
        return jsonify({
            "books": [book.to_dict() for book in paginated.items],
            "total": paginated.total,
            "pages": paginated.pages,
            "current_page": page,
        }), 200
    
    except Exception as e:
        logger.error(f"Error listing books: {str(e)}")
        return jsonify({"error": "Failed to list books"}), 500


@book_bp.route("/<book_id>", methods=["GET"])
@optional_user
def get_book(book_id):
    """Get book details.
    
    Returns:
        Book data
    """
    try:
        book = Book.query.get(book_id)
        if not book:
            return jsonify({"error": "Book not found"}), 404
        
        return jsonify(book.to_dict()), 200
    
    except Exception as e:
        logger.error(f"Error getting book: {str(e)}")
        return jsonify({"error": "Failed to get book"}), 500


@book_bp.route("/search", methods=["GET"])
@optional_user
def search_books():
    """Search books by query.
    
    Query parameters:
        q: Search query (required)
        page: Page number (default: 1)
        per_page: Results per page (default: 20)
    
    Returns:
        Search results
    """
    try:
        query = request.args.get("q", "")
        if not query:
            return jsonify({"error": "Search query is required"}), 400
        
        page = request.args.get("page", 1, type=int)
        per_page = request.args.get("per_page", 20, type=int)
        
        results = BookService.search_books(query, page, per_page)
        return jsonify(results), 200
    
    except Exception as e:
        logger.error(f"Error searching books: {str(e)}")
        return jsonify({"error": "Search failed"}), 500


@book_bp.route("/genre/<genre>", methods=["GET"])
@optional_user
def books_by_genre(genre):
    """Get books by genre.
    
    Returns:
        Books in the specified genre
    """
    try:
        page = request.args.get("page", 1, type=int)
        results = BookService.get_books_by_genre(genre, page)
        return jsonify(results), 200
    
    except Exception as e:
        logger.error(f"Error getting books by genre: {str(e)}")
        return jsonify({"error": "Failed to get books"}), 500


@book_bp.route("/popular", methods=["GET"])
def get_popular_books():
    """Get most popular books.
    
    Returns:
        Top books by rating
    """
    try:
        limit = request.args.get("limit", 10, type=int)
        books = BookService.get_popular_books(limit)
        return jsonify({
            "books": [book.to_dict() for book in books],
        }), 200
    
    except Exception as e:
        logger.error(f"Error getting popular books: {str(e)}")
        return jsonify({"error": "Failed to get books"}), 500


# Author endpoints

@book_bp.route("/authors/<author_id>", methods=["GET"])
def get_author(author_id):
    """Get author details and books.
    
    Returns:
        Author data and their books
    """
    try:
        author = Author.query.get(author_id)
        if not author:
            return jsonify({"error": "Author not found"}), 404
        
        results = AuthorService.get_author_books(author_id)
        return jsonify(results), 200
    
    except AppException as e:
        return jsonify(e.to_dict()), e.status_code
    except Exception as e:
        logger.error(f"Error getting author: {str(e)}")
        return jsonify({"error": "Failed to get author"}), 500


# Review endpoints

@book_bp.route("/<book_id>/reviews", methods=["GET"])
def get_book_reviews(book_id):
    """Get reviews for a book.
    
    Returns:
        Book reviews
    """
    try:
        page = request.args.get("page", 1, type=int)
        results = ReviewService.get_book_reviews(book_id, page)
        return jsonify(results), 200
    
    except Exception as e:
        logger.error(f"Error getting reviews: {str(e)}")
        return jsonify({"error": "Failed to get reviews"}), 500


@book_bp.route("/<book_id>/reviews", methods=["POST"])
@jwt_required()
def create_review(book_id):
    """Create a book review.
    
    Expected JSON:
        {
            "rating": 4,
            "title": "Great book!",
            "content": "I really enjoyed reading this..."
        }
    
    Returns:
        Created review
    """
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        
        review = ReviewService.create_review(
            user_id=user_id,
            book_id=book_id,
            rating=data.get("rating", 0),
            title=data.get("title", ""),
            content=data.get("content", ""),
        )
        
        return jsonify({
            "message": "Review created successfully",
            "review": review.to_dict(),
        }), 201
    
    except AppException as e:
        return jsonify(e.to_dict()), e.status_code
    except Exception as e:
        logger.error(f"Error creating review: {str(e)}")
        return jsonify({"error": "Failed to create review"}), 500
