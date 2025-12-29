"""Community API endpoints."""

from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.services.community_service import CommunityService
from app.utils.exceptions import AppException, ValidationError, PermissionError
from app.models.community import Question, Answer, QuestionVolunteer
from app.models.subscription import Subscription
from app.models import UserProfile
from flask_jwt_extended import jwt_required, get_jwt_identity
from mongoengine import DoesNotExist
from app.utils.logger import get_logger
from mongoengine import DoesNotExist
from app import socketio
import uuid

logger = get_logger(__name__)

community_bp = Blueprint("community", __name__, url_prefix="/api/v1/community")


# ========================
# USER PROFILE ENDPOINTS
# ========================

@community_bp.route("/users/<username>", methods=["GET"])
def get_user_profile(username):
    """Get public user profile.
    
    Returns:
        Full profile with stats, recent activity
    """
    try:
        viewer_id = get_jwt_identity()
        profile = CommunityService.get_user_profile(username, viewer_id)
        return jsonify(profile), 200
    except DoesNotExist as e:
        return jsonify({"error": str(e)}), 404
    except PermissionError as e:
        return jsonify({"error": str(e)}), 403
    except Exception as e:
        logger.error(f"Error fetching profile: {e}")
        return jsonify({"error": "Internal server error"}), 500


@community_bp.route("/profile", methods=["PUT"])
@jwt_required()
def update_profile():
    """Update own profile."""
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        
        profile = CommunityService.update_user_profile(user_id, data)
        return jsonify(profile), 200
    except ValueError as e:
        return jsonify({"error": str(e)}), 400
    except Exception as e:
        logger.error(f"Error updating profile: {e}")
        return jsonify({"error": "Internal server error"}), 500


@community_bp.route("/profile/avatar", methods=["POST"])
@jwt_required()
def upload_avatar():
    """Upload avatar image."""
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        image_url = data.get('image_url')
        
        if not image_url:
            raise ValidationError("image_url is required")
        
        profile = CommunityService.upload_avatar(user_id, image_url)
        return jsonify(profile), 200
    except ValidationError as e:
        return jsonify({"error": str(e)}), 400
    except Exception as e:
        logger.error(f"Error uploading avatar: {e}")
        return jsonify({"error": "Internal server error"}), 500


@community_bp.route("/users/<user_id>/badges", methods=["GET"])
def get_user_badges(user_id):
    """Get user's earned badges."""
    try:
        badges = CommunityService.get_user_badges(user_id)
        return jsonify({"badges": badges}), 200
    except Exception as e:
        logger.error(f"Error fetching badges: {e}")
        return jsonify({"error": "Internal server error"}), 500


# ========================
# FOLLOW ENDPOINTS
# ========================

@community_bp.route("/users/<user_id>/follow", methods=["POST"])
@jwt_required()
def follow_user(user_id):
    """Follow a user."""
    try:
        follower_id = get_jwt_identity()
        result = CommunityService.follow_user(follower_id, user_id)
        return jsonify(result), 201
    except ValueError as e:
        return jsonify({"error": str(e)}), 400
    except Exception as e:
        logger.error(f"Error following user: {e}")
        return jsonify({"error": "Internal server error"}), 500


@community_bp.route("/users/<user_id>/follow", methods=["DELETE"])
@jwt_required()
def unfollow_user(user_id):
    """Unfollow a user."""
    try:
        follower_id = get_jwt_identity()
        result = CommunityService.unfollow_user(follower_id, user_id)
        return jsonify(result), 200
    except Exception as e:
        logger.error(f"Error unfollowing user: {e}")
        return jsonify({"error": "Internal server error"}), 500


@community_bp.route("/users/<user_id>/followers", methods=["GET"])
def get_followers(user_id):
    """Get user's followers."""
    try:
        page = request.args.get('page', 1, type=int)
        limit = request.args.get('limit', 20, type=int)
        
        result = CommunityService.get_followers(user_id, page, limit)
        return jsonify(result), 200
    except Exception as e:
        logger.error(f"Error fetching followers: {e}")
        return jsonify({"error": "Internal server error"}), 500


@community_bp.route("/users/<user_id>/following", methods=["GET"])
def get_following(user_id):
    """Get users that user is following."""
    try:
        page = request.args.get('page', 1, type=int)
        limit = request.args.get('limit', 20, type=int)
        
        result = CommunityService.get_following(user_id, page, limit)
        return jsonify(result), 200
    except Exception as e:
        logger.error(f"Error fetching following: {e}")
        return jsonify({"error": "Internal server error"}), 500


@community_bp.route("/follow-suggestions", methods=["GET"])
@jwt_required()
def get_follow_suggestions():
    """Get suggested users to follow."""
    try:
        user_id = get_jwt_identity()
        limit = request.args.get('limit', 10, type=int)
        
        suggestions = CommunityService.get_follow_suggestions(user_id, limit)
        return jsonify({"suggestions": suggestions}), 200
    except Exception as e:
        logger.error(f"Error fetching suggestions: {e}")
        return jsonify({"error": "Internal server error"}), 500


# ========================
# REVIEW ENDPOINTS
# ========================

@community_bp.route("/reviews", methods=["POST"])
@jwt_required()
def create_review():
    """Create a review."""
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        
        required = ['book_id', 'rating', 'content']
        for field in required:
            if field not in data:
                raise ValidationError(f"Missing required field: {field}")
        
        review = CommunityService.create_review(
            user_id,
            data['book_id'],
            data
        )
        return jsonify(review), 201
    except ValidationError as e:
        return jsonify({"error": str(e)}), 400
    except Exception as e:
        logger.error(f"Error creating review: {e}")
        return jsonify({"error": "Internal server error"}), 500


@community_bp.route("/reviews/<review_id>", methods=["PUT"])
@jwt_required()
def update_review(review_id):
    """Update a review."""
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        
        review = CommunityService.update_review(user_id, review_id, data)
        return jsonify(review), 200
    except DoesNotExist:
        return jsonify({"error": "Review not found"}), 404
    except Exception as e:
        logger.error(f"Error updating review: {e}")
        return jsonify({"error": "Internal server error"}), 500


@community_bp.route("/reviews/<review_id>", methods=["DELETE"])
@jwt_required()
def delete_review(review_id):
    """Delete a review."""
    try:
        user_id = get_jwt_identity()
        result = CommunityService.delete_review(user_id, review_id)
        return jsonify(result), 200
    except DoesNotExist:
        return jsonify({"error": "Review not found"}), 404
    except Exception as e:
        logger.error(f"Error deleting review: {e}")
        return jsonify({"error": "Internal server error"}), 500


@community_bp.route("/books/<book_id>/reviews", methods=["GET"])
def get_book_reviews(book_id):
    """Get reviews for a book."""
    try:
        sort_by = request.args.get('sort_by', 'recent')
        page = request.args.get('page', 1, type=int)
        limit = request.args.get('limit', 10, type=int)
        
        result = CommunityService.get_book_reviews(book_id, sort_by, page, limit)
        return jsonify(result), 200
    except Exception as e:
        logger.error(f"Error fetching book reviews: {e}")
        return jsonify({"error": "Internal server error"}), 500


@community_bp.route("/users/<user_id>/reviews", methods=["GET"])
def get_user_reviews(user_id):
    """Get user's reviews."""
    try:
        page = request.args.get('page', 1, type=int)
        limit = request.args.get('limit', 10, type=int)
        
        result = CommunityService.get_user_reviews(user_id, page, limit)
        return jsonify(result), 200
    except Exception as e:
        logger.error(f"Error fetching user reviews: {e}")
        return jsonify({"error": "Internal server error"}), 500


@community_bp.route("/reviews/<review_id>/like", methods=["POST"])
@jwt_required()
def like_review(review_id):
    """Like a review."""
    try:
        user_id = get_jwt_identity()
        result = CommunityService.like_review(user_id, review_id)
        return jsonify(result), 201
    except DoesNotExist:
        return jsonify({"error": "Review not found"}), 404
    except ValueError as e:
        return jsonify({"error": str(e)}), 400
    except Exception as e:
        logger.error(f"Error liking review: {e}")
        return jsonify({"error": "Internal server error"}), 500


@community_bp.route("/reviews/<review_id>/like", methods=["DELETE"])
@jwt_required()
def unlike_review(review_id):
    """Unlike a review."""
    try:
        user_id = get_jwt_identity()
        result = CommunityService.unlike_review(user_id, review_id)
        return jsonify(result), 200
    except Exception as e:
        logger.error(f"Error unliking review: {e}")
        return jsonify({"error": "Internal server error"}), 500


@community_bp.route("/reviews/<review_id>/comments", methods=["POST"])
@jwt_required()
def add_review_comment(review_id):
    """Add comment to review."""
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        
        content = data.get('content')
        if not content:
            raise ValidationError("content is required")
        
        comment = CommunityService.add_review_comment(
            user_id,
            review_id,
            content,
            data.get('parent_comment_id')
        )
        return jsonify(comment), 201
    except ValidationError as e:
        return jsonify({"error": str(e)}), 400
    except DoesNotExist:
        return jsonify({"error": "Review not found"}), 404
    except Exception as e:
        logger.error(f"Error adding review comment: {e}")
        return jsonify({"error": "Internal server error"}), 500


# ========================
# POST & FEED ENDPOINTS
# ========================

@community_bp.route("/posts", methods=["POST"])
@jwt_required()
def create_post():
    """Create a post."""
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        
        if not data.get('content'):
            raise ValidationError("content is required")
        
        post = CommunityService.create_post(user_id, data)
        return jsonify(post), 201
    except ValidationError as e:
        return jsonify({"error": str(e)}), 400
    except Exception as e:
        logger.error(f"Error creating post: {e}")
        return jsonify({"error": "Internal server error"}), 500


@community_bp.route("/posts/<post_id>", methods=["PUT"])
@jwt_required()
def update_post(post_id):
    """Update a post."""
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        
        post = CommunityService.update_post(user_id, post_id, data)
        return jsonify(post), 200
    except DoesNotExist:
        return jsonify({"error": "Post not found"}), 404
    except Exception as e:
        logger.error(f"Error updating post: {e}")
        return jsonify({"error": "Internal server error"}), 500


@community_bp.route("/posts/<post_id>", methods=["DELETE"])
@jwt_required()
def delete_post(post_id):
    """Delete a post."""
    try:
        user_id = get_jwt_identity()
        result = CommunityService.delete_post(user_id, post_id)
        return jsonify(result), 200
    except DoesNotExist:
        return jsonify({"error": "Post not found"}), 404
    except Exception as e:
        logger.error(f"Error deleting post: {e}")
        return jsonify({"error": "Internal server error"}), 500


@community_bp.route("/feed", methods=["GET"])
@jwt_required()
def get_community_feed():
    """Get community feed."""
    try:
        viewer_id = get_jwt_identity()
        feed_type = request.args.get('type', 'following')
        page = request.args.get('page', 1, type=int)
        limit = request.args.get('limit', 20, type=int)
        
        result = CommunityService.get_community_feed(viewer_id, feed_type, page, limit)
        return jsonify(result), 200
    except Exception as e:
        logger.error(f"Error fetching feed: {e}")
        return jsonify({"error": "Internal server error"}), 500


@community_bp.route("/posts/<post_id>/like", methods=["POST"])
@jwt_required()
def like_post(post_id):
    """Like a post."""
    try:
        user_id = get_jwt_identity()
        result = CommunityService.like_post(user_id, post_id)
        return jsonify(result), 201
    except DoesNotExist:
        return jsonify({"error": "Post not found"}), 404
    except ValueError as e:
        return jsonify({"error": str(e)}), 400
    except Exception as e:
        logger.error(f"Error liking post: {e}")
        return jsonify({"error": "Internal server error"}), 500


# ========================
# QUESTION & ANSWER ENDPOINTS
# ========================


@community_bp.route("/questions", methods=["POST"])
@jwt_required()
def create_question():
    """Create a new question — only authors or subscribed users allowed. Accepts community_ids for visibility."""
    try:
        user_id = get_jwt_identity()
        data = request.get_json() or {}
        title = data.get('title')
        content = data.get('content')
        book_id = data.get('book_id')
        community_ids = data.get('community_ids', [])
        tags = data.get('tags', [])
        if not title or not content or not book_id or not community_ids:
            raise ValidationError('title, content, book_id, and community_ids are required')
        # Use service method for permission and creation
        q = CommunityService.create_question(user_id, book_id, title, content, community_ids, tags)
        return jsonify(q), 201
    except ValidationError as e:
        return jsonify({'error': str(e)}), 400
    except PermissionError as e:
        return jsonify({'error': str(e)}), 403
    except Exception as e:
        logger.error(f"Error creating question: {e}")
        return jsonify({"error": "Internal server error"}), 500


@community_bp.route("/questions/<question_id>", methods=["GET"])
@jwt_required(optional=True)
def get_question(question_id):
    """Get question details and answers."""
    try:
        q = Question.objects.get(id=question_id)
        answers = Answer.objects(question_id=q.id).order_by('-created_at')
        ans_list = []
        for a in answers:
            ans_list.append({'id': str(a.id), 'user_id': str(a.user_id.id), 'content': a.content, 'likes_count': a.likes_count, 'is_accepted': a.is_accepted, 'created_at': a.created_at.isoformat()})

        data = q.to_dict()
        data['answers'] = ans_list
        return jsonify(data), 200
    except DoesNotExist:
        return jsonify({'error': 'Question not found'}), 404
    except Exception as e:
        logger.error(f"Error fetching question: {e}")
        return jsonify({"error": "Internal server error"}), 500


@community_bp.route('/me', methods=['GET'])
@jwt_required(optional=True)
def get_current_user():
    """Return current user's community role and subscription status and capabilities."""
    try:
        user_id = get_jwt_identity()
        if not user_id:
            return jsonify({'is_authenticated': False, 'can_post_question': False, 'can_volunteer': False, 'can_answer': False}), 200

        profile = UserProfile.objects(user_id=user_id).first()
        subscription = Subscription.objects(user_id=user_id).first()

        is_subscribed = bool(subscription and subscription.can_access_premium_content())
        is_author = bool(profile and getattr(profile, 'community_role', None) == 'author')

        can_post_question = is_author or is_subscribed
        can_volunteer = is_subscribed
        can_answer = True  # any authenticated user (including free) can answer

        return jsonify({
            'is_authenticated': True,
            'user_id': str(user_id),
            'community_role': profile.community_role if profile else None,
            'is_subscribed': is_subscribed,
            'can_post_question': can_post_question,
            'can_volunteer': can_volunteer,
            'can_answer': can_answer
        }), 200
    except Exception as e:
        logger.error(f"Error fetching current user: {e}")
        return jsonify({'error': 'Internal server error'}), 500


@community_bp.route('/notifications', methods=['GET'])
@jwt_required()
def list_notifications():
    """List notifications for the current user (paginated)."""
    try:
        user_id = get_jwt_identity()
        filter_type = request.args.get('filter', 'all')
        page = request.args.get('page', 1, type=int)
        limit = request.args.get('limit', 20, type=int)

        result = CommunityService.get_notifications(user_id, filter_type, page, limit)
        return jsonify(result), 200
    except Exception as e:
        logger.error(f"Error fetching notifications: {e}")
        return jsonify({'error': 'Internal server error'}), 500


@community_bp.route("/questions", methods=["GET"])
@jwt_required(optional=True)
def list_questions():
    """List questions, optionally filtered by book or community."""
    try:
        page = request.args.get('page', 1, type=int)
        limit = request.args.get('limit', 20, type=int)
        book_id = request.args.get('book_id')
        community_id = request.args.get('community_id')
        result = CommunityService.get_questions_for_book(book_id, community_id, page, limit)
        return jsonify(result), 200
    except Exception as e:
        logger.error(f"Error listing questions: {e}")
        return jsonify({"error": "Internal server error"}), 500


@community_bp.route('/questions/<question_id>/answers/<answer_id>/accept', methods=['POST'])
@jwt_required()
def accept_answer(question_id, answer_id):
    """Accept an answer for a question. Only question author or moderator may accept."""
    try:
        user_id = get_jwt_identity()

        q = Question.objects.get(id=question_id)
        a = Answer.objects.get(id=answer_id)

        # Permission: question author or moderator
        profile = UserProfile.objects(user_id=user_id).first()
        is_moderator = profile and getattr(profile, 'community_role', None) in ('moderator', 'admin')
        if str(q.user_id.id) != str(user_id) and not is_moderator:
            raise PermissionError('Only the question author or a moderator may accept an answer')

        # Mark previous accepted answer false (single accepted answer)
        Answer.objects(question_id=q.id, is_accepted=True).update(is_accepted=False)

        a.is_accepted = True
        a.save()

        # Notify answer author
        try:
            if str(a.user_id.id) != str(user_id):
                CommunityService.create_notification(
                    user_id=str(a.user_id.id),
                    actor_id=str(user_id),
                    notification_type='answer_accepted',
                    target_type='question',
                    target_id=str(q.id),
                    content=f'Your answer was accepted',
                    action_url=f'/qa/{q.id}'
                )
        except Exception:
            logger.exception('Failed to create notification for accepted answer')

        return jsonify({'status': 'accepted', 'answer_id': str(a.id)}), 200
    except DoesNotExist:
        return jsonify({'error': 'Question or answer not found'}), 404
    except PermissionError as e:
        return jsonify({'error': str(e)}), 403
    except Exception as e:
        logger.error(f"Error accepting answer: {e}")
        return jsonify({"error": "Internal server error"}), 500


@community_bp.route("/questions/<question_id>/volunteer", methods=["POST"])
@jwt_required()
def volunteer_reviewer(question_id):
    """Volunteer as a reviewer for a question — only authors or subscribed users."""
    try:
        user_id = get_jwt_identity()
        data = request.get_json() or {}

        # Permission: ONLY subscribed users may volunteer as reviewers
        subscription = Subscription.objects(user_id=user_id).first()
        if not (subscription and subscription.can_access_premium_content()):
            raise PermissionError('Only subscribed users may volunteer as reviewers')

        q = Question.objects.get(id=question_id)
        existing = QuestionVolunteer.objects(user_id=user_id, question_id=q.id).first()
        if existing:
            return jsonify({'status': 'already_volunteered'}), 200

        vol = QuestionVolunteer(user_id=user_id, question_id=q.id, message=data.get('message'))
        vol.save()

        q.volunteers_count = QuestionVolunteer.objects(question_id=q.id).count()
        q.save()

        # Notify question author about new volunteer
        try:
            if str(q.user_id.id) != str(user_id):
                CommunityService.create_notification(
                    user_id=str(q.user_id.id),
                    actor_id=str(user_id),
                    notification_type='volunteer_submitted',
                    target_type='question',
                    target_id=str(q.id),
                    content=f'A user volunteered to review your question',
                    action_url=f'/qa/{q.id}'
                )
        except Exception:
            logger.exception('Failed to create notification for volunteer')

        return jsonify(vol.to_dict()), 201
    except PermissionError as e:
        return jsonify({'error': str(e)}), 403
    except DoesNotExist:
        return jsonify({'error': 'Question not found'}), 404
    except Exception as e:
        logger.error(f"Error volunteering: {e}")
        return jsonify({"error": "Internal server error"}), 500


@community_bp.route("/posts/<post_id>/comments", methods=["POST"])
@jwt_required()
def add_post_comment(post_id):
    """Add comment to post."""
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        
        content = data.get('content')
        if not content:
            raise ValidationError("content is required")
        
        comment = CommunityService.add_post_comment(
            user_id,
            post_id,
            content,
            data.get('parent_comment_id')
        )
        return jsonify(comment), 201
    except ValidationError as e:
        return jsonify({"error": str(e)}), 400
    except DoesNotExist:
        return jsonify({"error": "Post not found"}), 404
    except Exception as e:
        logger.error(f"Error adding post comment: {e}")
        return jsonify({"error": "Internal server error"}), 500


@community_bp.route("/posts/<post_id>/share", methods=["POST"])
@jwt_required()
def share_post(post_id):
    """Share a post."""
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        share_type = data.get('share_type', 'repost')
        
        result = CommunityService.share_post(user_id, post_id, share_type)
        return jsonify(result), 201
    except DoesNotExist:
        return jsonify({"error": "Post not found"}), 404
    except Exception as e:
        logger.error(f"Error sharing post: {e}")
        return jsonify({"error": "Internal server error"}), 500


# ========================
# BOOK CLUB ENDPOINTS
# ========================

@community_bp.route("/book-clubs", methods=["POST"])
@jwt_required()
def create_book_club():
    """Create a book club."""
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        
        required = ['name', 'description']
        for field in required:
            if field not in data:
                raise ValidationError(f"Missing required field: {field}")
        
        club = CommunityService.create_book_club(user_id, data)
        return jsonify(club), 201
    except ValidationError as e:
        return jsonify({"error": str(e)}), 400
    except Exception as e:
        logger.error(f"Error creating book club: {e}")
        return jsonify({"error": "Internal server error"}), 500


@community_bp.route("/book-clubs/<club_id>", methods=["PUT"])
@jwt_required()
def update_book_club(club_id):
    """Update a book club."""
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        
        club = CommunityService.update_book_club(user_id, club_id, data)
        return jsonify(club), 200
    except DoesNotExist:
        return jsonify({"error": "Club not found"}), 404
    except PermissionError as e:
        return jsonify({"error": str(e)}), 403
    except Exception as e:
        logger.error(f"Error updating book club: {e}")
        return jsonify({"error": "Internal server error"}), 500


@community_bp.route("/book-clubs", methods=["GET"])
def browse_book_clubs():
    """Browse book clubs."""
    try:
        page = request.args.get('page', 1, type=int)
        limit = request.args.get('limit', 20, type=int)
        filters = {
            'privacy': request.args.get('privacy')
        }
        filters = {k: v for k, v in filters.items() if v}
        
        result = CommunityService.get_book_clubs(filters, page, limit)
        return jsonify(result), 200
    except Exception as e:
        logger.error(f"Error browsing book clubs: {e}")
        return jsonify({"error": "Internal server error"}), 500


@community_bp.route("/book-clubs/<club_id>", methods=["GET"])
def get_book_club_details(club_id):
    """Get book club details."""
    try:
        viewer_id = get_jwt_identity()
        club = CommunityService.get_club_details(club_id, viewer_id)
        return jsonify(club), 200
    except DoesNotExist:
        return jsonify({"error": "Club not found"}), 404
    except Exception as e:
        logger.error(f"Error fetching club details: {e}")
        return jsonify({"error": "Internal server error"}), 500


@community_bp.route("/book-clubs/<club_id>/join", methods=["POST"])
@jwt_required()
def join_book_club(club_id):
    """Join a book club."""
    try:
        user_id = get_jwt_identity()
        data = request.get_json() or {}
        
        result = CommunityService.join_book_club(
            user_id,
            club_id,
            data.get('invite_code')
        )
        return jsonify(result), 201
    except DoesNotExist:
        return jsonify({"error": "Club not found"}), 404
    except ValueError as e:
        return jsonify({"error": str(e)}), 400
    except Exception as e:
        logger.error(f"Error joining book club: {e}")
        return jsonify({"error": "Internal server error"}), 500


@community_bp.route("/book-clubs/<club_id>/leave", methods=["DELETE"])
@jwt_required()
def leave_book_club(club_id):
    """Leave a book club."""
    try:
        user_id = get_jwt_identity()
        result = CommunityService.leave_book_club(user_id, club_id)
        return jsonify(result), 200
    except DoesNotExist:
        return jsonify({"error": "Not a member of this club"}), 404
    except Exception as e:
        logger.error(f"Error leaving book club: {e}")
        return jsonify({"error": "Internal server error"}), 500


@community_bp.route("/book-clubs/<club_id>/current-book", methods=["POST"])
@jwt_required()
def set_club_current_book(club_id):
    """Set current book for club."""
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        
        required = ['book_id', 'start_date']
        for field in required:
            if field not in data:
                raise ValidationError(f"Missing required field: {field}")
        
        result = CommunityService.set_club_current_book(
            user_id,
            club_id,
            data['book_id'],
            data
        )
        return jsonify(result), 200
    except DoesNotExist:
        return jsonify({"error": "Club not found"}), 404
    except ValidationError as e:
        return jsonify({"error": str(e)}), 400
    except PermissionError as e:
        return jsonify({"error": str(e)}), 403
    except Exception as e:
        logger.error(f"Error setting current book: {e}")
        return jsonify({"error": "Internal server error"}), 500


@community_bp.route("/book-clubs/<club_id>/discussions", methods=["POST"])
@jwt_required()
def create_club_discussion(club_id):
    """Create discussion in club."""
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        
        required = ['title', 'content']
        for field in required:
            if field not in data:
                raise ValidationError(f"Missing required field: {field}")
        
        discussion = CommunityService.create_club_discussion(user_id, club_id, data)
        return jsonify(discussion), 201
    except ValidationError as e:
        return jsonify({"error": str(e)}), 400
    except PermissionError as e:
        return jsonify({"error": str(e)}), 403
    except Exception as e:
        logger.error(f"Error creating discussion: {e}")
        return jsonify({"error": "Internal server error"}), 500


@community_bp.route("/book-clubs/<club_id>/discussions", methods=["GET"])
def get_club_discussions(club_id):
    """Get club discussions."""
    try:
        page = request.args.get('page', 1, type=int)
        limit = request.args.get('limit', 10, type=int)
        
        result = CommunityService.get_club_discussions(club_id, page, limit)
        return jsonify(result), 200
    except Exception as e:
        logger.error(f"Error fetching discussions: {e}")
        return jsonify({"error": "Internal server error"}), 500


# ========================
# READING CHALLENGE ENDPOINTS
# ========================

@community_bp.route("/challenges", methods=["POST"])
@jwt_required()
def create_reading_challenge():
    """Create a reading challenge."""
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        
        required = ['title', 'challenge_type', 'target_value', 'start_date', 'end_date']
        for field in required:
            if field not in data:
                raise ValidationError(f"Missing required field: {field}")
        
        challenge = CommunityService.create_reading_challenge(user_id, data)
        return jsonify(challenge), 201
    except ValidationError as e:
        return jsonify({"error": str(e)}), 400
    except Exception as e:
        logger.error(f"Error creating challenge: {e}")
        return jsonify({"error": "Internal server error"}), 500


@community_bp.route("/challenges", methods=["GET"])
def browse_challenges():
    """Browse reading challenges."""
    try:
        page = request.args.get('page', 1, type=int)
        limit = request.args.get('limit', 20, type=int)
        filters = {}
        
        result = CommunityService.get_active_challenges(filters, page, limit)
        return jsonify(result), 200
    except Exception as e:
        logger.error(f"Error browsing challenges: {e}")
        return jsonify({"error": "Internal server error"}), 500


@community_bp.route("/challenges/<challenge_id>", methods=["GET"])
def get_challenge_details(challenge_id):
    """Get challenge details."""
    try:
        # Implementation for get challenge details
        from app.models import ReadingChallenge
        challenge = ReadingChallenge.objects(id=challenge_id).first()
        if not challenge:
            return jsonify({"error": "Challenge not found"}), 404
        return jsonify(challenge.to_dict()), 200
    except Exception as e:
        logger.error(f"Error fetching challenge: {e}")
        return jsonify({"error": "Internal server error"}), 500


@community_bp.route("/challenges/<challenge_id>/join", methods=["POST"])
@jwt_required()
def join_challenge(challenge_id):
    """Join a challenge."""
    try:
        user_id = get_jwt_identity()
        result = CommunityService.join_challenge(user_id, challenge_id)
        return jsonify(result), 201
    except DoesNotExist:
        return jsonify({"error": "Challenge not found"}), 404
    except ValueError as e:
        return jsonify({"error": str(e)}), 400
    except Exception as e:
        logger.error(f"Error joining challenge: {e}")
        return jsonify({"error": "Internal server error"}), 500


@community_bp.route("/challenges/<challenge_id>/leaderboard", methods=["GET"])
def get_challenge_leaderboard(challenge_id):
    """Get challenge leaderboard."""
    try:
        page = request.args.get('page', 1, type=int)
        limit = request.args.get('limit', 20, type=int)
        
        result = CommunityService.get_challenge_leaderboard(challenge_id, page, limit)
        return jsonify(result), 200
    except Exception as e:
        logger.error(f"Error fetching leaderboard: {e}")
        return jsonify({"error": "Internal server error"}), 500


@community_bp.route("/challenges/<challenge_id>/progress", methods=["PUT"])
@jwt_required()
def update_challenge_progress(challenge_id):
    """Update challenge progress."""
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        
        book_id = data.get('book_id')
        if not book_id:
            raise ValidationError("book_id is required")
        
        progress = CommunityService.update_challenge_progress(user_id, challenge_id, book_id)
        return jsonify(progress), 200
    except DoesNotExist:
        return jsonify({"error": "Challenge or participant not found"}), 404
    except ValidationError as e:
        return jsonify({"error": str(e)}), 400
    except Exception as e:
        logger.error(f"Error updating progress: {e}")
        return jsonify({"error": "Internal server error"}), 500


# ========================
# ACTIVITY & NOTIFICATION ENDPOINTS
# ========================

@community_bp.route("/activity", methods=["GET"])
@jwt_required()
def get_activity_feed():
    """Get personalized activity feed."""
    try:
        viewer_id = get_jwt_identity()
        page = request.args.get('page', 1, type=int)
        limit = request.args.get('limit', 20, type=int)
        
        result = CommunityService.get_user_activity_feed(viewer_id, viewer_id, page, limit)
        return jsonify(result), 200
    except Exception as e:
        logger.error(f"Error fetching activity: {e}")
        return jsonify({"error": "Internal server error"}), 500


@community_bp.route("/users/<user_id>/activity", methods=["GET"])
def get_user_activity(user_id):
    """Get user's public activity."""
    try:
        viewer_id = get_jwt_identity()
        page = request.args.get('page', 1, type=int)
        limit = request.args.get('limit', 20, type=int)
        
        result = CommunityService.get_user_activity_feed(user_id, viewer_id, page, limit)
        return jsonify(result), 200
    except Exception as e:
        logger.error(f"Error fetching user activity: {e}")
        return jsonify({"error": "Internal server error"}), 500


@community_bp.route("/notifications", methods=["GET"])
@jwt_required()
def get_notifications():
    """Get user notifications."""
    try:
        user_id = get_jwt_identity()
        filter_type = request.args.get('filter', 'all')
        page = request.args.get('page', 1, type=int)
        limit = request.args.get('limit', 20, type=int)
        
        result = CommunityService.get_notifications(user_id, filter_type, page, limit)
        return jsonify(result), 200
    except Exception as e:
        logger.error(f"Error fetching notifications: {e}")
        return jsonify({"error": "Internal server error"}), 500


@community_bp.route("/notifications/<notification_id>/read", methods=["PUT"])
@jwt_required()
def mark_notification_read(notification_id):
    """Mark notification as read."""
    try:
        user_id = get_jwt_identity()
        result = CommunityService.mark_notification_read(user_id, notification_id)
        return jsonify(result), 200
    except DoesNotExist:
        return jsonify({"error": "Notification not found"}), 404
    except Exception as e:
        logger.error(f"Error marking notification read: {e}")
        return jsonify({"error": "Internal server error"}), 500


@community_bp.route("/notifications/mark-all-read", methods=["PUT"])
@jwt_required()
def mark_all_notifications_read():
    """Mark all notifications as read."""
    try:
        user_id = get_jwt_identity()
        result = CommunityService.mark_all_read(user_id)
        return jsonify(result), 200
    except Exception as e:
        logger.error(f"Error marking all read: {e}")
        return jsonify({"error": "Internal server error"}), 500


@community_bp.route("/notifications/unread-count", methods=["GET"])
@jwt_required()
def get_unread_count():
    """Get unread notification count."""
    try:
        user_id = get_jwt_identity()
        result = CommunityService.get_unread_count(user_id)
        return jsonify(result), 200
    except Exception as e:
        logger.error(f"Error fetching unread count: {e}")
        return jsonify({"error": "Internal server error"}), 500


# ========================
# MODERATION ENDPOINTS
# ========================

@community_bp.route('/questions/<question_id>/answers', methods=['POST'])
@jwt_required()
def post_answer(question_id):
    """Post an answer to a question — any authenticated user (including free) may answer."""
    try:
        user_id = get_jwt_identity()
        data = request.get_json() or {}
        content = data.get('content')
        if not content:
            raise ValidationError('content is required')
        ans = CommunityService.answer_question(user_id, question_id, content)
        return jsonify(ans), 201
    except ValidationError as e:
        return jsonify({'error': str(e)}), 400
    except DoesNotExist:
        return jsonify({'error': 'Question not found'}), 404
    except Exception as e:
        logger.error(f"Error posting answer: {e}")
        return jsonify({"error": "Internal server error"}), 500
    except Exception as e:
        logger.error(f"Error reporting content: {e}")
        return jsonify({"error": "Internal server error"}), 500


@community_bp.route("/reports", methods=["GET"])
@jwt_required()
def get_pending_reports():
    """Get pending reports (moderators only)."""
    try:
        # Check moderator role
        from app.models import User
        user = User.objects(id=get_jwt_identity()).first()
        if not user or not user.is_admin:
            return jsonify({"error": "Only moderators can view reports"}), 403
        
        from app.models import Report
        page = request.args.get('page', 1, type=int)
        limit = request.args.get('limit', 20, type=int)
        skip = (page - 1) * limit
        
        reports = Report.objects(status='pending').skip(skip).limit(limit)
        total = Report.objects(status='pending').count()
        
        report_list = [r.to_dict() for r in reports]
        
        return jsonify({
            'reports': report_list,
            'total': total,
            'page': page,
            'pages': (total + limit - 1) // limit
        }), 200
    except Exception as e:
        logger.error(f"Error fetching reports: {e}")
        return jsonify({"error": "Internal server error"}), 500


@community_bp.route("/reports/<report_id>", methods=["PUT"])
@jwt_required()
def review_report(report_id):
    """Review and action a report (moderators only)."""
    try:
        moderator_id = get_jwt_identity()
        from app.models import User
        user = User.objects(id=moderator_id).first()
        if not user or not user.is_admin:
            return jsonify({"error": "Only moderators can review reports"}), 403
        
        data = request.get_json()
        action = data.get('action')
        if not action:
            raise ValidationError("action is required")
        
        result = CommunityService.review_report(moderator_id, report_id, action, data.get('notes'))
        return jsonify(result), 200
    except ValidationError as e:
        return jsonify({"error": str(e)}), 400
    except DoesNotExist:
        return jsonify({"error": "Report not found"}), 404
    except Exception as e:
        logger.error(f"Error reviewing report: {e}")
        return jsonify({"error": "Internal server error"}), 500
