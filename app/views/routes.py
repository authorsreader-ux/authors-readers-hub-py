"""
View routes for handling template rendering.
Connects Flask routes to the HTML templates created with TailwindCSS and Alpine.js
"""

from flask import Blueprint, render_template, current_app, request
from flask_jwt_extended import jwt_required, get_jwt_identity, verify_jwt_in_request
from app.services.book_service import BookService
from app.services.reddit_service import RedditService
from app.services.community_service import CommunityService
from app.services.reading_service import ReadingService
from app.models.book import Book
from app.utils.logger import get_logger

logger = get_logger(__name__)

# Create blueprint for views
views_bp = Blueprint('views', __name__, template_folder='templates')


@views_bp.route('/')
def index():
    """Render the homepage"""
    return render_template('landing.html')

@views_bp.route('/home')
def home():
    """Render the old home page for logged in users"""
    return render_template('home.html')

@views_bp.route('/login')
def login():
    """Render the login page"""
    return render_template('login.html')

@views_bp.route('/signup')
def signup():
    """Render the signup page"""
    return render_template('signup.html')


@views_bp.route('/library')
def library():
    """Render the library page with book listings and filters"""
    try:
        # Get query parameters
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        genre = request.args.get('genre')
        search = request.args.get('q')
        
        # Fetch books from database
        if search:
            result = BookService.search_books(search, page, per_page)
        elif genre:
            result = BookService.get_books_by_genre(genre, page, per_page)
        else:
            # Get all published books
            query = Book.objects(is_published=True)
            total = query.count()
            skip = (page - 1) * per_page
            books = query.skip(skip).limit(per_page)
            result = {
                'items': [book.to_dict() for book in books],
                'total': total,
                'pages': (total + per_page - 1) // per_page,
                'current_page': page
            }
        
        return render_template('library.html', books=result.get('items', []), pagination=result)
    except Exception as e:
        logger.error(f"Error loading library: {str(e)}")
        return render_template('library.html', books=[], pagination={})


@views_bp.route('/reader/<book_id>')
def reader(book_id):
    """Render the reader interface for a specific book"""
    try:
        # Fetch book details from database
        book = Book.objects(id=book_id).first()
        if not book:
            return render_template('error.html', error='Book not found'), 404
        
        # Get reading progress if user is logged in
        reading_progress = None
        try:
            verify_jwt_in_request(optional=True)
            user_id = get_jwt_identity()
            if user_id:
                reading_progress = ReadingService.get_reading_progress(user_id, book_id)
        except:
            pass
        
        return render_template('reader.html', book=book.to_dict(), progress=reading_progress)
    except Exception as e:
        logger.error(f"Error loading reader: {str(e)}")
        return render_template('error.html', error='Failed to load book'), 500


@views_bp.route('/dashboard')
def dashboard():
    """Render the user dashboard with reading stats and progress"""
    try:
        # Get user if logged in
        user_id = None
        stats = None
        recent_books = []
        try:
            verify_jwt_in_request(optional=True)
            user_id = get_jwt_identity()
            if user_id:
                stats = ReadingService.get_user_stats(user_id)
                recent_books = ReadingService.get_recent_books(user_id, limit=10)
        except:
            pass
        
        # Get popular books for recommendations
        popular_books = BookService.get_popular_books(limit=6)
        
        return render_template(
            'dashboard.html',
            stats=stats,
            recent_books=recent_books,
            popular_books=[b.to_dict() for b in popular_books]
        )
    except Exception as e:
        logger.error(f"Error loading dashboard: {str(e)}")
        return render_template('dashboard.html', stats=None, recent_books=[], popular_books=[])


@views_bp.route('/subscription')
@views_bp.route('/pricing')
def pricing():
    """Render the pricing/subscription page"""
    return render_template('pricing.html')


@views_bp.route('/settings')
@jwt_required()
def settings():
    """Render the user settings page with real user data"""
    try:
        from app.models.user import User
        from app.models.subscription import Subscription
        
        user_id = get_jwt_identity()
        user = User.objects(id=user_id).first()
        
        if not user:
            return render_template('error.html', error='User not found'), 404
        
        # Get subscription info
        subscription = Subscription.objects(user_id=user_id, is_active=True).first()
        
        return render_template(
            'settings.html',
            user=user.to_dict(),
            subscription=subscription.to_dict() if subscription else None
        )
    except Exception as e:
        logger.error(f"Error loading settings: {str(e)}")
        return render_template('settings.html', user=None, subscription=None)


@views_bp.route('/settings/profile')
@jwt_required()
def settings_profile():
    """Render settings page with profile tab active"""
    try:
        from app.models.user import User
        from app.models import UserProfile
        
        user_id = get_jwt_identity()
        user = User.objects(id=user_id).first()
        profile = UserProfile.objects(user_id=user_id).first()
        
        return render_template(
            'settings.html',
            user=user.to_dict() if user else None,
            profile=profile.to_dict() if profile else None,
            active_tab='profile'
        )
    except Exception as e:
        logger.error(f"Error loading profile settings: {str(e)}")
        return render_template('settings.html')


@views_bp.route('/settings/security')
@jwt_required()
def settings_security():
    """Render settings page with security tab active"""
    try:
        from app.models.user import User
        
        user_id = get_jwt_identity()
        user = User.objects(id=user_id).first()
        
        return render_template(
            'settings.html',
            user=user.to_dict() if user else None,
            active_tab='security'
        )
    except Exception as e:
        logger.error(f"Error loading security settings: {str(e)}")
        return render_template('settings.html')


@views_bp.route('/settings/preferences')
@jwt_required()
def settings_preferences():
    """Render settings page with preferences tab active"""
    try:
        from app.models.user import User
        
        user_id = get_jwt_identity()
        user = User.objects(id=user_id).first()
        
        return render_template(
            'settings.html',
            user=user.to_dict() if user else None,
            active_tab='preferences'
        )
    except Exception as e:
        logger.error(f"Error loading preferences: {str(e)}")
        return render_template('settings.html')


@views_bp.route('/settings/notifications')
@jwt_required()
def settings_notifications():
    """Render settings page with notifications tab active"""
    try:
        from app.models.user import User
        
        user_id = get_jwt_identity()
        user = User.objects(id=user_id).first()
        
        return render_template(
            'settings.html',
            user=user.to_dict() if user else None,
            active_tab='notifications'
        )
    except Exception as e:
        logger.error(f"Error loading notification settings: {str(e)}")
        return render_template('settings.html')


@views_bp.route('/settings/privacy')
@jwt_required()
def settings_privacy():
    """Render settings page with privacy tab active"""
    try:
        from app.models.user import User
        
        user_id = get_jwt_identity()
        user = User.objects(id=user_id).first()
        
        return render_template(
            'settings.html',
            user=user.to_dict() if user else None,
            active_tab='privacy'
        )
    except Exception as e:
        logger.error(f"Error loading privacy settings: {str(e)}")
        return render_template('settings.html')


@views_bp.route('/settings/billing')
@jwt_required()
def settings_billing():
    """Render settings page with billing tab active"""
    try:
        from app.models.user import User
        from app.models.subscription import Subscription
        from app.models.payment import Payment
        
        user_id = get_jwt_identity()
        user = User.objects(id=user_id).first()
        subscription = Subscription.objects(user_id=user_id).first()
        
        # Get recent payments
        payments = Payment.objects(user_id=user_id).order_by('-created_at').limit(10)
        
        return render_template(
            'settings.html',
            user=user.to_dict() if user else None,
            subscription=subscription.to_dict() if subscription else None,
            payments=[p.to_dict() for p in payments],
            active_tab='billing'
        )
    except Exception as e:
        logger.error(f"Error loading billing settings: {str(e)}")
        return render_template('settings.html')


@views_bp.route('/settings/support')
@jwt_required()
def settings_support():
    """Render settings page with support tab active"""
    try:
        from app.models.user import User
        
        user_id = get_jwt_identity()
        user = User.objects(id=user_id).first()
        
        return render_template(
            'settings.html',
            user=user.to_dict() if user else None,
            active_tab='support'
        )
    except Exception as e:
        logger.error(f"Error loading support settings: {str(e)}")
        return render_template('settings.html')


@views_bp.route('/community')
def community():
    """Render the community hub page with real activity and stats"""
    try:
        from app.models.community import Post, Review, Question
        
        # Get recent activity
        recent_posts = Post.objects().order_by('-created_at').limit(5)
        recent_reviews = Review.objects().order_by('-created_at').limit(5)
        recent_questions = Question.objects().order_by('-created_at').limit(5)
        
        # Get stats
        total_posts = Post.objects().count()
        total_reviews = Review.objects().count()
        total_questions = Question.objects().count()
        
        stats = {
            'total_posts': total_posts,
            'total_reviews': total_reviews,
            'total_questions': total_questions
        }
        
        return render_template(
            'community_hub.html',
            recent_posts=[p.to_dict() for p in recent_posts],
            recent_reviews=[r.to_dict() for r in recent_reviews],
            recent_questions=[q.to_dict() for q in recent_questions],
            stats=stats
        )
    except Exception as e:
        logger.error(f"Error loading community hub: {str(e)}")
        return render_template('community_hub.html', recent_posts=[], recent_reviews=[], recent_questions=[], stats={})


@views_bp.route('/community/feed')
def community_feed():
    """Render the community feed page with real posts"""
    try:
        from app.models.community import Post
        
        page = request.args.get('page', 1, type=int)
        limit = request.args.get('limit', 20, type=int)
        
        # Fetch real posts from database
        total = Post.objects().count()
        skip = (page - 1) * limit
        posts = Post.objects().order_by('-created_at').skip(skip).limit(limit)
        
        pagination = {
            'page': page,
            'pages': (total + limit - 1) // limit,
            'total': total
        }
        
        return render_template(
            'community_feed.html',
            posts=[p.to_dict() for p in posts],
            pagination=pagination
        )
    except Exception as e:
        logger.error(f"Error loading community feed: {str(e)}")
        return render_template('community_feed.html', posts=[], pagination={})


@views_bp.route('/community/profile/<username>')
def community_profile(username):
    """Render user profile page with real user data"""
    try:
        # Get viewer ID if logged in
        viewer_id = None
        try:
            verify_jwt_in_request(optional=True)
            viewer_id = get_jwt_identity()
        except:
            pass
        
        # Fetch user profile from database
        profile = CommunityService.get_user_profile(username, viewer_id)
        
        return render_template('community_profile.html', profile=profile, username=username)
    except Exception as e:
        logger.error(f"Error loading profile: {str(e)}")
        return render_template('error.html', error='Profile not found'), 404


@views_bp.route('/community/clubs')
def community_clubs():
    """Render book clubs page with real clubs data"""
    try:
        from app.models.community import BookClub
        
        page = request.args.get('page', 1, type=int)
        limit = request.args.get('limit', 20, type=int)
        
        # Fetch real book clubs from database
        total = BookClub.objects(is_active=True).count()
        skip = (page - 1) * limit
        clubs = BookClub.objects(is_active=True).order_by('-member_count').skip(skip).limit(limit)
        
        pagination = {
            'page': page,
            'pages': (total + limit - 1) // limit,
            'total': total
        }
        
        return render_template(
            'community_clubs.html',
            clubs=[c.to_dict() for c in clubs],
            pagination=pagination
        )
    except Exception as e:
        logger.error(f"Error loading book clubs: {str(e)}")
        return render_template('community_clubs.html', clubs=[], pagination={})


@views_bp.route('/community/challenges')
def community_challenges():
    """Render reading challenges page with real challenges data"""
    try:
        from app.models.community import ReadingChallenge
        
        page = request.args.get('page', 1, type=int)
        limit = request.args.get('limit', 20, type=int)
        status = request.args.get('status', 'active')  # active, upcoming, completed
        
        # Build query based on status
        from datetime import datetime
        now = datetime.utcnow()
        
        if status == 'active':
            query = ReadingChallenge.objects(start_date__lte=now, end_date__gte=now)
        elif status == 'upcoming':
            query = ReadingChallenge.objects(start_date__gt=now)
        elif status == 'completed':
            query = ReadingChallenge.objects(end_date__lt=now)
        else:
            query = ReadingChallenge.objects()
        
        # Paginate
        total = query.count()
        skip = (page - 1) * limit
        challenges = query.order_by('-participant_count').skip(skip).limit(limit)
        
        pagination = {
            'page': page,
            'pages': (total + limit - 1) // limit,
            'total': total
        }
        
        return render_template(
            'community_challenges.html',
            challenges=[c.to_dict() for c in challenges],
            pagination=pagination,
            status=status
        )
    except Exception as e:
        logger.error(f"Error loading reading challenges: {str(e)}")
        return render_template('community_challenges.html', challenges=[], pagination={})


@views_bp.route('/community/notifications')
@jwt_required()
def community_notifications():
    """Render notifications page with real notifications"""
    try:
        from app.models.community import Notification
        
        user_id = get_jwt_identity()
        page = request.args.get('page', 1, type=int)
        limit = request.args.get('limit', 20, type=int)
        
        # Fetch user's notifications
        total = Notification.objects(recipient_id=user_id).count()
        skip = (page - 1) * limit
        notifications = Notification.objects(recipient_id=user_id).order_by('-created_at').skip(skip).limit(limit)
        
        # Count unread notifications
        unread_count = Notification.objects(recipient_id=user_id, is_read=False).count()
        
        pagination = {
            'page': page,
            'pages': (total + limit - 1) // limit,
            'total': total
        }
        
        return render_template(
            'community_notifications.html',
            notifications=[n.to_dict() for n in notifications],
            unread_count=unread_count,
            pagination=pagination
        )
    except Exception as e:
        logger.error(f"Error loading notifications: {str(e)}")
        return render_template('community_notifications.html', notifications=[], unread_count=0, pagination={})


@views_bp.route('/community/moderation')
@jwt_required()
def community_moderation():
    """Render moderator interface for reviewing reports with real data"""
    try:
        from app.models.community import Report
        
        user_id = get_jwt_identity()
        page = request.args.get('page', 1, type=int)
        limit = request.args.get('limit', 20, type=int)
        status = request.args.get('status', 'pending')  # pending, resolved, dismissed
        
        # Fetch reports (in a real app, check if user is a moderator)
        query = Report.objects(status=status) if status else Report.objects()
        total = query.count()
        skip = (page - 1) * limit
        reports = query.order_by('-created_at').skip(skip).limit(limit)
        
        pagination = {
            'page': page,
            'pages': (total + limit - 1) // limit,
            'total': total
        }
        
        return render_template(
            'community_moderation.html',
            reports=[r.to_dict() for r in reports],
            pagination=pagination,
            status=status
        )
    except Exception as e:
        logger.error(f"Error loading moderation: {str(e)}")
        return render_template('community_moderation.html', reports=[], pagination={})


@views_bp.route('/reddit')
def reddit_community():
    """Render a Reddit-like community feed page with real posts from database"""
    try:
        # Get query parameters
        page = request.args.get('page', 1, type=int)
        limit = request.args.get('limit', 20, type=int)
        sort_by = request.args.get('sort', 'hot')
        subreddit_id = request.args.get('subreddit_id')
        
        # Fetch real posts from database
        result = RedditService.list_posts(
            subreddit_id=subreddit_id,
            sort_by=sort_by,
            page=page,
            limit=limit
        )
        
        posts = result.get('posts', [])
        pagination = {
            'page': result.get('page', page),
            'pages': result.get('pages', 1),
            'total': result.get('total', 0)
        }
        
        return render_template('reddit_community.html', posts=posts, pagination=pagination)
    except Exception as e:
        logger.error(f"Error loading reddit community: {str(e)}")
        return render_template('reddit_community.html', posts=[], pagination={})


@views_bp.route('/qa')
def qa_index():
    """Render the Q&A landing page with real questions from database."""
    try:
        # Get query parameters
        page = request.args.get('page', 1, type=int)
        limit = request.args.get('limit', 20, type=int)
        book_id = request.args.get('book_id')
        community_id = request.args.get('community_id')
        
        # Fetch real questions from database
        result = CommunityService.get_questions_for_book(
            book_id=book_id,
            community_id=community_id,
            page=page,
            limit=limit
        )
        
        questions = result.get('questions', [])
        pagination = {
            'page': result.get('page', page),
            'limit': result.get('limit', limit)
        }
        
        return render_template('quora_qa.html', questions=questions, pagination=pagination)
    except Exception as e:
        logger.error(f"Error loading Q&A: {str(e)}")
        return render_template('quora_qa.html', questions=[], pagination={})


@views_bp.route('/qa/<question_id>')
def qa_question(question_id):
    """Render single question page with answers from database."""
    try:
        from app.models.community import Question
        
        # Fetch question details
        question = Question.objects(id=question_id).first()
        if not question:
            return render_template('error.html', error='Question not found'), 404
        
        # Fetch answers
        page = request.args.get('page', 1, type=int)
        answers_result = CommunityService.get_answers_for_question(question_id, page=page)
        
        return render_template(
            'quora_question.html',
            question=question.to_dict(),
            answers=answers_result.get('answers', []),
            pagination=answers_result
        )
    except Exception as e:
        logger.error(f"Error loading question: {str(e)}")
        return render_template('error.html', error='Failed to load question'), 500


@views_bp.route('/communities')
def communities():
    """Render the Reddit-like communities page with real subreddits."""
    try:
        # Get query parameters
        page = request.args.get('page', 1, type=int)
        limit = request.args.get('limit', 20, type=int)
        category = request.args.get('category')
        sort_by = request.args.get('sort', 'members')
        
        # Fetch real subreddits from database
        result = RedditService.list_subreddits(
            category=category,
            sort_by=sort_by,
            page=page,
            limit=limit
        )
        
        subreddits = result.get('subreddits', [])
        pagination = {
            'page': result.get('page', page),
            'pages': result.get('pages', 1),
            'total': result.get('total', 0)
        }
        
        return render_template('reddit_communities.html', subreddits=subreddits, pagination=pagination)
    except Exception as e:
        logger.error(f"Error loading communities: {str(e)}")
        return render_template('reddit_communities.html', subreddits=[], pagination={})

@views_bp.route('/qa-feed')
def qa_feed():
    """Render Q&A feed page with real questions."""
    try:
        page = request.args.get('page', 1, type=int)
        limit = request.args.get('limit', 20, type=int)
        
        # Fetch questions from database
        result = CommunityService.get_questions_for_book(
            book_id=None,
            community_id=None,
            page=page,
            limit=limit
        )
        
        return render_template(
            'reddit_qa_feed.html',
            questions=result.get('questions', []),
            pagination=result
        )
    except Exception as e:
        logger.error(f"Error loading Q&A feed: {str(e)}")
        return render_template('reddit_qa_feed.html', questions=[], pagination={})

@views_bp.route('/reviews-feed')
def reviews_feed():
    """Render reviews feed page with real reviews."""
    try:
        page = request.args.get('page', 1, type=int)
        limit = request.args.get('limit', 20, type=int)
        book_id = request.args.get('book_id')
        sort_by = request.args.get('sort', 'recent')
        
        if book_id:
            # Get reviews for specific book
            result = CommunityService.get_book_reviews(book_id, sort_by, page, limit)
        else:
            # Get all recent reviews
            from app.models.reading import Review
            total = Review.objects().count()
            skip = (page - 1) * limit
            reviews = Review.objects().order_by('-created_at').skip(skip).limit(limit)
            result = {
                'reviews': [r.to_dict() for r in reviews],
                'total': total,
                'page': page
            }
        
        return render_template(
            'reddit_reviews_feed.html',
            reviews=result.get('reviews', []),
            pagination=result
        )
    except Exception as e:
        logger.error(f"Error loading reviews feed: {str(e)}")
        return render_template('reddit_reviews_feed.html', reviews=[], pagination={})

@views_bp.route('/authors')
def authors():
    """Render authors directory page with real author data."""
    try:
        from app.models.book import Author
        
        page = request.args.get('page', 1, type=int)
        limit = request.args.get('limit', 20, type=int)
        search = request.args.get('q')
        
        # Build query
        if search:
            query = Author.objects(name__icontains=search)
        else:
            query = Author.objects()
        
        # Paginate
        total = query.count()
        skip = (page - 1) * limit
        authors_list = query.skip(skip).limit(limit)
        
        pagination = {
            'page': page,
            'pages': (total + limit - 1) // limit,
            'total': total
        }
        
        return render_template(
            'reddit_authors.html',
            authors=[a.to_dict() for a in authors_list],
            pagination=pagination
        )
    except Exception as e:
        logger.error(f"Error loading authors: {str(e)}")
        return render_template('reddit_authors.html', authors=[], pagination={})
