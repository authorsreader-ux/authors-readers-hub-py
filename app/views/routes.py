"""
View routes for handling template rendering.
Connects Flask routes to the HTML templates created with TailwindCSS and Alpine.js
"""

from flask import Blueprint, render_template, current_app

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
    return render_template('library.html')


@views_bp.route('/reader/<int:book_id>')
def reader(book_id):
    """Render the reader interface for a specific book"""
    # In a real app, fetch book details from database
    return render_template('reader.html', book_id=book_id)


@views_bp.route('/dashboard')
def dashboard():
    """Render the user dashboard with reading stats and progress"""
    return render_template('dashboard.html')


@views_bp.route('/subscription')
@views_bp.route('/pricing')
def pricing():
    """Render the pricing/subscription page"""
    return render_template('pricing.html')


@views_bp.route('/settings')
def settings():
    """Render the user settings page"""
    return render_template('settings.html')


@views_bp.route('/settings/profile')
def settings_profile():
    """Render settings page with profile tab active"""
    return render_template('settings.html')


@views_bp.route('/settings/security')
def settings_security():
    """Render settings page with security tab active"""
    return render_template('settings.html')


@views_bp.route('/settings/preferences')
def settings_preferences():
    """Render settings page with preferences tab active"""
    return render_template('settings.html')


@views_bp.route('/settings/notifications')
def settings_notifications():
    """Render settings page with notifications tab active"""
    return render_template('settings.html')


@views_bp.route('/settings/privacy')
def settings_privacy():
    """Render settings page with privacy tab active"""
    return render_template('settings.html')


@views_bp.route('/settings/billing')
def settings_billing():
    """Render settings page with billing tab active"""
    return render_template('settings.html')


@views_bp.route('/settings/support')
def settings_support():
    """Render settings page with support tab active"""
    return render_template('settings.html')


@views_bp.route('/community')
def community():
    """Render the community hub page"""
    return render_template('community_hub.html')


@views_bp.route('/community/feed')
def community_feed():
    """Render the community feed page"""
    return render_template('community_feed.html')


@views_bp.route('/community/profile/<username>')
def community_profile(username):
    """Render user profile page"""
    return render_template('community_profile.html', username=username)


@views_bp.route('/community/clubs')
def community_clubs():
    """Render book clubs page"""
    return render_template('community_clubs.html')


@views_bp.route('/community/challenges')
def community_challenges():
    """Render reading challenges page"""
    return render_template('community_challenges.html')


@views_bp.route('/community/notifications')
def community_notifications():
    """Render notifications page"""
    return render_template('community_notifications.html')


@views_bp.route('/community/moderation')
def community_moderation():
    """Render moderator interface for reviewing reports"""
    return render_template('community_moderation.html')


@views_bp.route('/reddit')
def reddit_community():
    """Render a Reddit-like community feed page with sample posts"""
    # Sample posts - in a real app these would come from the database
    posts = [
        {
            'title': 'What book changed how you think?',
            'author': 'reader_jane',
            'time': '2 hours ago',
            'score': 124,
            'comments': 34,
            'excerpt': 'Share a book that fundamentally changed your perspective and why it did.'
        },
        {
            'title': 'Self-publishing tips for first-timers',
            'author': 'indie_author',
            'time': '1 day ago',
            'score': 89,
            'comments': 12,
            'excerpt': 'My experience with formatting, cover design, and choosing distribution channels.'
        },
        {
            'title': 'Best sci-fi worldbuilding examples',
            'author': 'scifi_fan',
            'time': '3 days ago',
            'score': 210,
            'comments': 58,
            'excerpt': 'Which authors do worldbuilding exceptionally well and what are your favorite details?'
        }
    ]
    return render_template('reddit_community.html', posts=posts)


@views_bp.route('/qa')
def qa_index():
    """Render the Q&A landing page with sample questions for preview."""
    # Sample questions for UI preview; real data comes from API
    questions = [
        {
            'id': '1',
            'title': 'How do I market my self-published novel?',
            'author': 'author_mike',
            'created_at': '2 days ago',
            'answers_count': 3,
            'excerpt': 'Looking for practical, low-cost strategies to reach readers.'
        },
        {
            'id': '2',
            'title': 'What are common copyediting mistakes to avoid?',
            'author': 'editor_anna',
            'created_at': '1 week ago',
            'answers_count': 5,
            'excerpt': 'Formatting and common grammar pitfalls for indie authors.'
        }
    ]
    return render_template('quora_qa.html', questions=questions)


@views_bp.route('/qa/<question_id>')
def qa_question(question_id):
    """Render single question page (client loads details via API)."""
    return render_template('quora_question.html', question_id=question_id)


@views_bp.route('/communities')
def communities():
    """Render the Reddit-like communities page."""
    return render_template('reddit_communities.html')

@views_bp.route('/qa-feed')
def qa_feed():
    """Render Q&A feed page."""
    return render_template('reddit_qa_feed.html')

@views_bp.route('/reviews-feed')
def reviews_feed():
    """Render reviews feed page."""
    return render_template('reddit_reviews_feed.html')

@views_bp.route('/authors')
def authors():
    """Render authors directory page."""
    return render_template('reddit_authors.html')
