"""Reddit-like ecosystem API endpoints."""

from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from datetime import datetime
import logging

from app.services.reddit_service import RedditService
from app.utils.validators import ValidationError
from mongoengine import DoesNotExist

logger = logging.getLogger(__name__)

reddit_bp = Blueprint('reddit', __name__, url_prefix='/api/v1/reddit')


# ========================
# SUBREDDIT ENDPOINTS
# ========================

@reddit_bp.route('/subreddits', methods=['POST'])
@jwt_required()
def create_subreddit():
    """Create a new subreddit."""
    try:
        user_id = get_jwt_identity()
        data = request.get_json() or {}
        
        name = data.get('name', '').strip()
        display_name = data.get('display_name', '').strip()
        
        if not name or not display_name:
            raise ValidationError("name and display_name required")
        
        subreddit = RedditService.create_subreddit(
            user_id=user_id,
            name=name,
            display_name=display_name,
            description=data.get('description', ''),
            category=data.get('category', 'general'),
            is_private=data.get('is_private', False)
        )
        
        return jsonify(subreddit), 201
    except ValidationError as e:
        return jsonify({'error': str(e)}), 400
    except ValueError as e:
        return jsonify({'error': str(e)}), 409
    except Exception as e:
        logger.error(f"Error creating subreddit: {e}")
        return jsonify({'error': 'Internal server error'}), 500


@reddit_bp.route('/subreddits', methods=['GET'])
def list_subreddits():
    """List subreddits."""
    try:
        category = request.args.get('category')
        sort_by = request.args.get('sort', 'members')
        page = int(request.args.get('page', 1))
        limit = int(request.args.get('limit', 20))
        
        result = RedditService.list_subreddits(
            category=category,
            sort_by=sort_by,
            page=page,
            limit=limit
        )
        
        return jsonify(result), 200
    except Exception as e:
        logger.error(f"Error listing subreddits: {e}")
        return jsonify({'error': 'Internal server error'}), 500


@reddit_bp.route('/subreddits/<subreddit_id>', methods=['GET'])
def get_subreddit(subreddit_id):
    """Get subreddit details."""
    try:
        subreddit = RedditService.get_subreddit(subreddit_id)
        return jsonify(subreddit), 200
    except DoesNotExist:
        return jsonify({'error': 'Subreddit not found'}), 404
    except Exception as e:
        logger.error(f"Error fetching subreddit: {e}")
        return jsonify({'error': 'Internal server error'}), 500


@reddit_bp.route('/subreddits/<subreddit_id>/join', methods=['POST'])
@jwt_required()
def join_subreddit(subreddit_id):
    """Join a subreddit."""
    try:
        user_id = get_jwt_identity()
        result = RedditService.join_subreddit(user_id, subreddit_id)
        return jsonify(result), 200
    except DoesNotExist:
        return jsonify({'error': 'Subreddit not found'}), 404
    except ValueError as e:
        return jsonify({'error': str(e)}), 409
    except Exception as e:
        logger.error(f"Error joining subreddit: {e}")
        return jsonify({'error': 'Internal server error'}), 500


@reddit_bp.route('/subreddits/<subreddit_id>/leave', methods=['POST'])
@jwt_required()
def leave_subreddit(subreddit_id):
    """Leave a subreddit."""
    try:
        user_id = get_jwt_identity()
        result = RedditService.leave_subreddit(user_id, subreddit_id)
        return jsonify(result), 200
    except (DoesNotExist, PermissionError) as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        logger.error(f"Error leaving subreddit: {e}")
        return jsonify({'error': 'Internal server error'}), 500


# ========================
# POST ENDPOINTS
# ========================

@reddit_bp.route('/posts', methods=['POST'])
@jwt_required()
def create_post():
    """Create a new post in a subreddit."""
    try:
        user_id = get_jwt_identity()
        data = request.get_json() or {}
        
        subreddit_id = data.get('subreddit_id')
        title = data.get('title', '').strip()
        
        if not subreddit_id or not title:
            raise ValidationError("subreddit_id and title required")
        
        post = RedditService.create_post(
            user_id=user_id,
            subreddit_id=subreddit_id,
            title=title,
            content=data.get('content', ''),
            post_type=data.get('post_type', 'text'),
            url=data.get('url', ''),
            image_url=data.get('image_url', ''),
            tags=data.get('tags', [])
        )
        
        return jsonify(post), 201
    except ValidationError as e:
        return jsonify({'error': str(e)}), 400
    except DoesNotExist:
        return jsonify({'error': 'Subreddit not found'}), 404
    except PermissionError as e:
        return jsonify({'error': str(e)}), 403
    except Exception as e:
        logger.error(f"Error creating post: {e}")
        return jsonify({'error': 'Internal server error'}), 500


@reddit_bp.route('/posts', methods=['GET'])
def list_posts():
    """List posts."""
    try:
        subreddit_id = request.args.get('subreddit_id')
        sort_by = request.args.get('sort', 'new')
        page = int(request.args.get('page', 1))
        limit = int(request.args.get('limit', 20))
        
        result = RedditService.list_posts(
            subreddit_id=subreddit_id,
            sort_by=sort_by,
            page=page,
            limit=limit
        )
        
        return jsonify(result), 200
    except Exception as e:
        logger.error(f"Error listing posts: {e}")
        return jsonify({'error': 'Internal server error'}), 500


@reddit_bp.route('/posts/<post_id>', methods=['GET'])
def get_post(post_id):
    """Get post details."""
    try:
        post = RedditService.get_post(post_id)
        return jsonify(post), 200
    except DoesNotExist:
        return jsonify({'error': 'Post not found'}), 404
    except Exception as e:
        logger.error(f"Error fetching post: {e}")
        return jsonify({'error': 'Internal server error'}), 500


@reddit_bp.route('/posts/<post_id>/upvote', methods=['POST'])
@jwt_required()
def upvote_post(post_id):
    """Upvote a post."""
    try:
        user_id = get_jwt_identity()
        result = RedditService.upvote_post(user_id, post_id)
        return jsonify(result), 200
    except DoesNotExist:
        return jsonify({'error': 'Post not found'}), 404
    except ValueError as e:
        return jsonify({'error': str(e)}), 409
    except Exception as e:
        logger.error(f"Error upvoting post: {e}")
        return jsonify({'error': 'Internal server error'}), 500


@reddit_bp.route('/posts/<post_id>/downvote', methods=['POST'])
@jwt_required()
def downvote_post(post_id):
    """Downvote a post."""
    try:
        user_id = get_jwt_identity()
        result = RedditService.downvote_post(user_id, post_id)
        return jsonify(result), 200
    except DoesNotExist:
        return jsonify({'error': 'Post not found'}), 404
    except ValueError as e:
        return jsonify({'error': str(e)}), 409
    except Exception as e:
        logger.error(f"Error downvoting post: {e}")
        return jsonify({'error': 'Internal server error'}), 500


# ========================
# COMMENT ENDPOINTS
# ========================

@reddit_bp.route('/posts/<post_id>/comments', methods=['POST'])
@jwt_required()
def add_comment(post_id):
    """Add a comment to a post."""
    try:
        user_id = get_jwt_identity()
        data = request.get_json() or {}
        
        content = data.get('content', '').strip()
        if not content:
            raise ValidationError("content required")
        
        comment = RedditService.add_comment(
            user_id=user_id,
            post_id=post_id,
            content=content,
            parent_comment_id=data.get('parent_comment_id')
        )
        
        return jsonify(comment), 201
    except ValidationError as e:
        return jsonify({'error': str(e)}), 400
    except (DoesNotExist, PermissionError) as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        logger.error(f"Error adding comment: {e}")
        return jsonify({'error': 'Internal server error'}), 500


@reddit_bp.route('/comments/<comment_id>/upvote', methods=['POST'])
@jwt_required()
def upvote_comment(comment_id):
    """Upvote a comment."""
    try:
        user_id = get_jwt_identity()
        result = RedditService.upvote_comment(user_id, comment_id)
        return jsonify(result), 200
    except DoesNotExist:
        return jsonify({'error': 'Comment not found'}), 404
    except ValueError as e:
        return jsonify({'error': str(e)}), 409
    except Exception as e:
        logger.error(f"Error upvoting comment: {e}")
        return jsonify({'error': 'Internal server error'}), 500


# ========================
# ADVERTISEMENT ENDPOINTS
# ========================

@reddit_bp.route('/ads', methods=['POST'])
@jwt_required()
def create_ad():
    """Create an advertisement."""
    try:
        user_id = get_jwt_identity()
        data = request.get_json() or {}
        
        required = ['title', 'image_url', 'target_url', 'target_subreddits']
        if not all(k in data for k in required):
            raise ValidationError(f"Required fields: {', '.join(required)}")
        
        # Parse dates
        start_date = datetime.fromisoformat(data.get('start_date')).date()
        end_date = datetime.fromisoformat(data.get('end_date')).date()
        
        ad = RedditService.create_ad(
            user_id=user_id,
            title=data['title'],
            content=data.get('content', ''),
            image_url=data['image_url'],
            target_url=data['target_url'],
            target_subreddit_ids=data['target_subreddits'],
            start_date=start_date,
            end_date=end_date,
            category=data.get('category', 'book'),
            budget=float(data.get('budget', 0))
        )
        
        return jsonify(ad), 201
    except ValidationError as e:
        return jsonify({'error': str(e)}), 400
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        logger.error(f"Error creating ad: {e}")
        return jsonify({'error': 'Internal server error'}), 500


@reddit_bp.route('/ads', methods=['GET'])
def get_active_ads():
    """Get active advertisements."""
    try:
        subreddit_id = request.args.get('subreddit_id')
        limit = int(request.args.get('limit', 3))
        
        result = RedditService.get_active_ads(
            subreddit_id=subreddit_id,
            limit=limit
        )
        
        return jsonify(result), 200
    except Exception as e:
        logger.error(f"Error fetching ads: {e}")
        return jsonify({'error': 'Internal server error'}), 500


@reddit_bp.route('/ads/<ad_id>/impression', methods=['POST'])
def record_ad_impression(ad_id):
    """Record an ad impression."""
    try:
        result = RedditService.record_ad_impression(ad_id)
        return jsonify(result), 200
    except DoesNotExist:
        return jsonify({'error': 'Ad not found'}), 404
    except Exception as e:
        logger.error(f"Error recording impression: {e}")
        return jsonify({'error': 'Internal server error'}), 500


@reddit_bp.route('/ads/<ad_id>/click', methods=['POST'])
def record_ad_click(ad_id):
    """Record an ad click."""
    try:
        result = RedditService.record_ad_click(ad_id)
        return jsonify(result), 200
    except DoesNotExist:
        return jsonify({'error': 'Ad not found'}), 404
    except Exception as e:
        logger.error(f"Error recording click: {e}")
        return jsonify({'error': 'Internal server error'}), 500


# ========================
# QUESTION & ANSWER IN SUBREDDITS
# ========================

@reddit_bp.route('/subreddits/<subreddit_id>/questions', methods=['POST'])
@jwt_required()
def post_question_to_subreddit(subreddit_id):
    """Post a question in a subreddit."""
    try:
        user_id = get_jwt_identity()
        data = request.get_json() or {}
        
        title = data.get('title', '').strip()
        content = data.get('content', '').strip()
        
        if not title or not content:
            raise ValidationError("title and content required")
        
        result = RedditService.post_question_to_subreddit(
            user_id=user_id,
            subreddit_id=subreddit_id,
            title=title,
            content=content,
            tags=data.get('tags', [])
        )
        
        return jsonify(result), 201
    except ValidationError as e:
        return jsonify({'error': str(e)}), 400
    except (DoesNotExist, PermissionError) as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        logger.error(f"Error posting question: {e}")
        return jsonify({'error': 'Internal server error'}), 500


@reddit_bp.route('/subreddits/<subreddit_id>/reviews', methods=['GET'])
def get_subreddit_reviews(subreddit_id):
    """Get reviews in a subreddit."""
    try:
        page = int(request.args.get('page', 1))
        limit = int(request.args.get('limit', 10))
        
        result = RedditService.get_subreddit_reviews(
            subreddit_id=subreddit_id,
            page=page,
            limit=limit
        )
        
        return jsonify(result), 200
    except Exception as e:
        logger.error(f"Error fetching reviews: {e}")
        return jsonify({'error': 'Internal server error'}), 500
