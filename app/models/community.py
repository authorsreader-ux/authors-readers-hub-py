"""Community models for social features, reviews, book clubs, and challenges."""

from mongoengine import (
    Document, StringField, IntField, FloatField, BooleanField, DateTimeField, 
    ReferenceField, ListField, DictField, EmbeddedDocument, EmbeddedDocumentField,
    DateField, SequenceField, ObjectIdField
)
from datetime import datetime
from typing import Optional, List


class BaseDocument(Document):
    """Base MongoDB document with common fields and methods."""
    
    meta = {'abstract': True}
    
    created_at = DateTimeField(default=datetime.utcnow)
    updated_at = DateTimeField(default=datetime.utcnow)
    
    def to_dict(self):
        """Convert document instance to dictionary.
        
        Returns:
            Dictionary representation of the document
        """
        data = self.to_mongo().to_dict()
        # Convert ObjectId to string for JSON serialization
        if '_id' in data:
            data['id'] = str(data['_id'])
            del data['_id']
        # Convert datetime objects to ISO format strings
        for key, value in data.items():
            if isinstance(value, datetime):
                data[key] = value.isoformat()
        return data
    
    def update(self, **kwargs):
        """Update document attributes.
        
        Args:
            **kwargs: Attributes to update
        """
        for key, value in kwargs.items():
            if hasattr(self, key):
                setattr(self, key, value)
        self.updated_at = datetime.utcnow()
    
    def save(self, *args, **kwargs):
        """Save document to database."""
        self.updated_at = datetime.utcnow()
        super().save(*args, **kwargs)
    
    def delete(self):
        """Delete document from database."""
        super().delete()


# ========================
# USER PROFILE & FOLLOW MODELS
# ========================

class UserProfile(BaseDocument):
    """Extended user profile for community features.
    
    Attributes:
        user_id: Reference to User model
        display_name: Public display name (unique, 3-30 chars)
        bio: User biography (max 500 chars)
        avatar_url: Profile picture URL
        cover_photo_url: Cover/banner photo URL
        location: User's location (optional)
        website: Personal website URL (optional)
        is_public: Profile visibility
        reading_preferences: JSON with favorite genres, authors
        total_books_read: Computed count
        total_reviews: Computed count
        total_followers: Computed count
        total_following: Computed count
        badges: Array of earned badges
        social_links: JSON with social media links
        is_verified: Verification status
        community_role: Role in community ('member', 'moderator', 'ambassador', 'author')
        last_active: Last activity timestamp
    """
    
    user_id = ReferenceField('User', required=True, unique=True)
    display_name = StringField(required=True, unique=True, min_length=3, max_length=30)
    bio = StringField(max_length=500)
    avatar_url = StringField(max_length=500)
    cover_photo_url = StringField(max_length=500)
    location = StringField(max_length=100)
    website = StringField(max_length=500)
    is_public = BooleanField(default=True)
    reading_preferences = DictField()  # {genres: [...], authors: [...]}
    total_books_read = IntField(default=0)
    total_reviews = IntField(default=0)
    total_followers = IntField(default=0)
    total_following = IntField(default=0)
    badges = ListField(StringField(), default=list)  # Badge IDs or names
    social_links = DictField()  # {twitter: '...', instagram: '...', goodreads: '...'}
    is_verified = BooleanField(default=False)
    community_role = StringField(
        choices=['member', 'moderator', 'ambassador', 'author'],
        default='member'
    )
    last_active = DateTimeField(default=datetime.utcnow)
    
    meta = {
        'collection': 'user_profiles',
        'indexes': ['user_id', 'display_name', 'is_public', 'community_role']
    }


class UserFollow(BaseDocument):
    """Follow relationship between users.
    
    Attributes:
        follower_id: User who follows
        following_id: User being followed
        notification_enabled: Whether to notify follower of activity
    """
    
    follower_id = ReferenceField('User', required=True)
    following_id = ReferenceField('User', required=True)
    notification_enabled = BooleanField(default=True)
    
    meta = {
        'collection': 'user_follows',
        'indexes': [
            ('follower_id', 'following_id'),  # Unique constraint
            'follower_id',
            'following_id'
        ],
        'unique_with': ['follower_id', 'following_id']
    }


class UserBlock(BaseDocument):
    """Block relationship to prevent interactions.
    
    Attributes:
        blocker_id: User doing the blocking
        blocked_id: User being blocked
        reason: Optional reason for blocking
    """
    
    blocker_id = ReferenceField('User', required=True)
    blocked_id = ReferenceField('User', required=True)
    reason = StringField(max_length=500)
    
    meta = {
        'collection': 'user_blocks',
        'indexes': [
            ('blocker_id', 'blocked_id'),
            'blocker_id',
            'blocked_id'
        ],
        'unique_with': ['blocker_id', 'blocked_id']
    }


# ========================
# REVIEW & COMMENT MODELS
# ========================

class Review(BaseDocument):
    """Book review with rating and discussion.
    
    Attributes:
        user_id: Author of the review
        book_id: Book being reviewed
        rating: Star rating (1-5)
        title: Review title (optional, max 100 chars)
        content: Review text (50-5000 chars)
        spoiler_warning: Whether review contains spoilers
        reading_status: Current status ('reading', 'completed', 'dnf', 'want_to_read')
        likes_count: Number of likes
        comments_count: Number of comments
        is_featured: Whether review is featured
    """
    
    user_id = ReferenceField('User', required=True)
    book_id = ReferenceField('Book', required=True)
    rating = IntField(required=True, min_value=1, max_value=5)
    title = StringField(max_length=100)
    content = StringField(required=True, min_length=50, max_length=5000)
    spoiler_warning = BooleanField(default=False)
    reading_status = StringField(
        choices=['reading', 'completed', 'dnf', 'want_to_read'],
        default='completed'
    )
    likes_count = IntField(default=0)
    comments_count = IntField(default=0)
    is_featured = BooleanField(default=False)
    
    meta = {
        'collection': 'reviews',
        'indexes': [
            'user_id',
            'book_id',
            'created_at',
            ('user_id', 'book_id')
        ],
        'unique_with': ['user_id', 'book_id']
    }


class ReviewLike(BaseDocument):
    """Like on a review."""
    
    user_id = ReferenceField('User', required=True)
    review_id = ReferenceField('Review', required=True)
    
    meta = {
        'collection': 'review_likes',
        'indexes': [
            ('user_id', 'review_id'),
            'user_id',
            'review_id'
        ],
        'unique_with': ['user_id', 'review_id']
    }


class ReviewComment(BaseDocument):
    """Comment on a review (supports nested replies).
    
    Attributes:
        user_id: Author of the comment
        review_id: Review being commented on
        parent_comment_id: Parent comment for nested replies
        content: Comment text (10-1000 chars)
        likes_count: Number of likes
        is_deleted: Soft delete flag
    """
    
    user_id = ReferenceField('User', required=True)
    review_id = ReferenceField('Review', required=True)
    parent_comment_id = ReferenceField('ReviewComment')
    content = StringField(required=True, min_length=10, max_length=1000)
    likes_count = IntField(default=0)
    is_deleted = BooleanField(default=False)
    
    meta = {
        'collection': 'review_comments',
        'indexes': [
            'review_id',
            'parent_comment_id',
            'user_id',
            'created_at'
        ]
    }


# ========================
# POST & DISCUSSION MODELS
# ========================

class Post(BaseDocument):
    """Community post for discussions and recommendations.
    
    Attributes:
        user_id: Author of the post
        post_type: Type of post ('text', 'recommendation', 'poll', 'question', 'achievement')
        title: Post title (optional, max 200 chars)
        content: Post content (10-10000 chars)
        book_id: Optional reference to a book
        images: Array of image URLs (max 4)
        tags: Array of hashtags
        likes_count: Number of likes
        comments_count: Number of comments
        shares_count: Number of shares/reposts
        is_pinned: Whether post is pinned
        is_featured: Whether post is featured
        visibility: Post visibility ('public', 'followers', 'private')
    """
    
    user_id = ReferenceField('User', required=True)
    post_type = StringField(
        choices=['text', 'recommendation', 'poll', 'question', 'achievement'],
        default='text'
    )
    title = StringField(max_length=200)
    content = StringField(required=True, min_length=10, max_length=10000)
    book_id = ReferenceField('Book')
    images = ListField(StringField(max_length=500), default=list)  # Max 4 images
    tags = ListField(StringField(max_length=50), default=list)
    likes_count = IntField(default=0)
    comments_count = IntField(default=0)
    shares_count = IntField(default=0)
    is_pinned = BooleanField(default=False)
    is_featured = BooleanField(default=False)
    visibility = StringField(
        choices=['public', 'followers', 'private'],
        default='public'
    )
    
    meta = {
        'collection': 'posts',
        'indexes': [
            'user_id',
            'post_type',
            'book_id',
            'visibility',
            'is_pinned',
            'created_at'
        ]
    }


class PostLike(BaseDocument):
    """Like on a post."""
    
    user_id = ReferenceField('User', required=True)
    post_id = ReferenceField('Post', required=True)
    
    meta = {
        'collection': 'post_likes',
        'indexes': [
            ('user_id', 'post_id'),
            'user_id',
            'post_id'
        ],
        'unique_with': ['user_id', 'post_id']
    }


class PostComment(BaseDocument):
    """Comment on a post (supports nested replies).
    
    Attributes:
        user_id: Author of the comment
        post_id: Post being commented on
        parent_comment_id: Parent comment for nested replies
        content: Comment text (10-1000 chars)
        likes_count: Number of likes
        is_deleted: Soft delete flag
    """
    
    user_id = ReferenceField('User', required=True)
    post_id = ReferenceField('Post', required=True)
    parent_comment_id = ReferenceField('PostComment')
    content = StringField(required=True, min_length=10, max_length=1000)
    likes_count = IntField(default=0)
    is_deleted = BooleanField(default=False)
    
    meta = {
        'collection': 'post_comments',
        'indexes': [
            'post_id',
            'parent_comment_id',
            'user_id',
            'created_at'
        ]
    }


# ========================
# BOOK CLUB MODELS
# ========================

class BookClub(BaseDocument):
    """Book club for group reading and discussions.
    
    Attributes:
        creator_id: User who created the club
        name: Club name (5-100 chars)
        description: Club description (50-2000 chars)
        cover_image_url: Club cover image
        privacy: Privacy level ('public', 'private', 'invite_only')
        member_limit: Max members (optional)
        current_book_id: Currently reading book
        member_count: Number of members
        book_count: Total books read together
        tags: Genre and interest tags
        meeting_schedule: Optional meeting schedule description
        rules: Optional club guidelines
        is_active: Whether club is active
    """
    
    creator_id = ReferenceField('User', required=True)
    name = StringField(required=True, min_length=5, max_length=100)
    description = StringField(required=True, min_length=50, max_length=2000)
    cover_image_url = StringField(max_length=500)
    privacy = StringField(
        choices=['public', 'private', 'invite_only'],
        default='public'
    )
    member_limit = IntField()
    current_book_id = ReferenceField('Book')
    member_count = IntField(default=1)
    book_count = IntField(default=0)
    tags = ListField(StringField(max_length=50), default=list)
    meeting_schedule = StringField(max_length=500)
    rules = StringField(max_length=2000)
    is_active = BooleanField(default=True)
    
    meta = {
        'collection': 'book_clubs',
        'indexes': [
            'creator_id',
            'privacy',
            'is_active',
            'created_at'
        ]
    }


# ========================
# QUESTION & ANSWER MODELS
# ========================

class QuestionCommunity(BaseDocument):
    """Mapping between questions and communities for visibility control.
    
    Attributes:
        question_id: Reference to Question
        community_id: Reference to Community (BookClub, etc.)
    """
    question_id = ReferenceField('Question', required=True)
    community_id = ReferenceField('BookClub', required=True)  # Or another community model
    meta = {
        'collection': 'question_communities',
        'indexes': [
            ('question_id', 'community_id'),
            'community_id',
            'question_id'
        ],
        'unique_with': ['question_id', 'community_id']
    }

class Question(BaseDocument):
    """Question posted by users for community answers.

    Attributes:
        user_id: Author of the question
        title: Question title
        content: Question content
        tags: Optional tags
        answers_count: Number of answers
        volunteers_count: Number of volunteers (reviewers)
        is_open: Whether question is open for answers
    """

    user_id = ReferenceField('User', required=True)
    title = StringField(required=True, max_length=300)
    content = StringField(required=True, min_length=10, max_length=20000)
    tags = ListField(StringField(max_length=50), default=list)
    answers_count = IntField(default=0)
    volunteers_count = IntField(default=0)
    is_open = BooleanField(default=True)

    # Permissions: Only authors and subscribed users can create questions
    # This is enforced at the service/controller layer, not in the model

    meta = {
        'collection': 'questions',
        'indexes': ['user_id', 'title', 'is_open', 'created_at']
    }


class Answer(BaseDocument):
    """Answer to a question.

    Attributes:
        user_id: User who posted the answer
        question_id: Reference to the question
        content: Answer content
        likes_count: Number of likes
        is_accepted: Whether answer was accepted
    """

    user_id = ReferenceField('User', required=True)
    question_id = ReferenceField('Question', required=True)
    content = StringField(required=True, min_length=5, max_length=20000)
    likes_count = IntField(default=0)
    is_accepted = BooleanField(default=False)

    meta = {
        'collection': 'answers',
        'indexes': ['user_id', 'question_id', 'is_accepted', 'created_at']
    }


class QuestionVolunteer(BaseDocument):
    """User volunteering as reviewer for a question.

    Attributes:
        user_id: User volunteering
        question_id: Question being volunteered for
        message: Optional message from volunteer
    """

    user_id = ReferenceField('User', required=True)
    question_id = ReferenceField('Question', required=True)
    message = StringField(max_length=1000)

    meta = {
        'collection': 'question_volunteers',
        'indexes': [('user_id', 'question_id'), 'question_id', 'user_id']
    }


class BookClubMember(BaseDocument):
    """Membership in a book club.
    
    Attributes:
        club_id: Book club reference
        user_id: User who is a member
        role: Member role ('admin', 'moderator', 'member')
        is_active: Whether membership is active
    """
    
    club_id = ReferenceField('BookClub', required=True)
    user_id = ReferenceField('User', required=True)
    role = StringField(
        choices=['admin', 'moderator', 'member'],
        default='member'
    )
    is_active = BooleanField(default=True)
    
    meta = {
        'collection': 'book_club_members',
        'indexes': [
            ('club_id', 'user_id'),
            'club_id',
            'user_id',
            'role'
        ],
        'unique_with': ['club_id', 'user_id']
    }


class BookClubBook(BaseDocument):
    """Book in a club's reading schedule.
    
    Attributes:
        club_id: Book club
        book_id: Book being read
        start_date: Start reading date
        end_date: End reading date (optional)
        status: Reading status ('upcoming', 'current', 'completed')
        discussion_notes: Optional discussion notes
        added_by: User who added the book
    """
    
    club_id = ReferenceField('BookClub', required=True)
    book_id = ReferenceField('Book', required=True)
    start_date = DateField(required=True)
    end_date = DateField()
    status = StringField(
        choices=['upcoming', 'current', 'completed'],
        default='upcoming'
    )
    discussion_notes = StringField(max_length=5000)
    added_by = ReferenceField('User', required=True)
    
    meta = {
        'collection': 'book_club_books',
        'indexes': [
            'club_id',
            'book_id',
            'status',
            'start_date'
        ]
    }


class BookClubDiscussion(BaseDocument):
    """Discussion thread in a book club.
    
    Attributes:
        club_id: Book club
        book_id: Related book (optional, for general discussions)
        user_id: Author of the discussion
        title: Discussion title
        content: Discussion content
        replies_count: Number of replies
        is_pinned: Whether discussion is pinned
    """
    
    club_id = ReferenceField('BookClub', required=True)
    book_id = ReferenceField('Book')
    user_id = ReferenceField('User', required=True)
    title = StringField(required=True, max_length=200)
    content = StringField(required=True, min_length=10, max_length=5000)
    replies_count = IntField(default=0)
    is_pinned = BooleanField(default=False)
    
    meta = {
        'collection': 'book_club_discussions',
        'indexes': [
            'club_id',
            'book_id',
            'user_id',
            'is_pinned',
            'created_at'
        ]
    }


# ========================
# READING CHALLENGE MODELS
# ========================

class ReadingChallenge(BaseDocument):
    """Reading challenge for community engagement.
    
    Attributes:
        title: Challenge title
        description: Challenge description
        challenge_type: Type of challenge ('book_count', 'page_count', 'genre_diversity', etc.)
        target_value: Target number to achieve
        start_date: Challenge start date
        end_date: Challenge end date
        created_by: User who created (nullable for platform challenges)
        is_official: Whether it's an official platform challenge
        participant_count: Number of participants
        badge_icon_url: Reward badge image
        tags: Challenge tags
    """
    
    title = StringField(required=True, max_length=200)
    description = StringField(max_length=2000)
    challenge_type = StringField(
        choices=['book_count', 'page_count', 'genre_diversity', 'author_diversity', 'custom'],
        required=True
    )
    target_value = IntField(required=True)
    start_date = DateField(required=True)
    end_date = DateField(required=True)
    created_by = ReferenceField('User')
    is_official = BooleanField(default=False)
    participant_count = IntField(default=0)
    badge_icon_url = StringField(max_length=500)
    tags = ListField(StringField(max_length=50), default=list)
    
    meta = {
        'collection': 'reading_challenges',
        'indexes': [
            'created_by',
            'is_official',
            'start_date',
            'end_date'
        ]
    }


class ChallengeParticipant(BaseDocument):
    """Participant in a reading challenge.
    
    Attributes:
        challenge_id: Challenge reference
        user_id: Participating user
        current_progress: Current progress value
        completed_at: When challenge was completed
        is_completed: Whether challenge is completed
        is_public: Whether progress is publicly visible
    """
    
    challenge_id = ReferenceField('ReadingChallenge', required=True)
    user_id = ReferenceField('User', required=True)
    current_progress = IntField(default=0)
    completed_at = DateTimeField()
    is_completed = BooleanField(default=False)
    is_public = BooleanField(default=True)
    
    meta = {
        'collection': 'challenge_participants',
        'indexes': [
            ('challenge_id', 'user_id'),
            'challenge_id',
            'user_id',
            'is_completed'
        ],
        'unique_with': ['challenge_id', 'user_id']
    }


# ========================
# ACTIVITY & NOTIFICATION MODELS
# ========================

class ActivityFeed(BaseDocument):
    """User activity for community feed.
    
    Attributes:
        user_id: User performing the action
        activity_type: Type of activity ('reviewed_book', 'finished_book', 'started_book', etc.)
        target_type: Type of target object (Review, Post, Book, etc.)
        target_id: ID of target object
        metadata: Additional context (JSON)
        is_public: Whether activity is public
    """
    
    user_id = ReferenceField('User', required=True)
    activity_type = StringField(
        choices=[
            'reviewed_book', 'finished_book', 'started_book',
            'joined_club', 'completed_challenge', 'followed_user',
            'created_post', 'liked_review', 'commented'
        ],
        required=True
    )
    target_type = StringField(required=True)  # Review, Post, Book, etc.
    target_id = StringField(required=True)
    metadata = DictField()
    is_public = BooleanField(default=True)
    
    meta = {
        'collection': 'activity_feed',
        'indexes': [
            ('user_id', 'created_at'),
            'user_id',
            'activity_type',
            'created_at'
        ]
    }


class Notification(BaseDocument):
    """User notification for activities.
    
    Attributes:
        user_id: Recipient of notification
        actor_id: User who triggered the notification
        notification_type: Type of notification
        target_type: Type of target object
        target_id: ID of target object
        content: Notification message
        is_read: Whether notification has been read
        action_url: Deep link to relevant content
    """
    
    user_id = ReferenceField('User', required=True)
    actor_id = ReferenceField('User')
    notification_type = StringField(
        choices=[
            'new_follower', 'review_like', 'review_comment',
            'post_like', 'post_comment', 'club_invite',
            'challenge_complete', 'mention', 'reply'
        ],
        required=True
    )
    target_type = StringField()
    target_id = StringField()
    content = StringField(max_length=500)
    is_read = BooleanField(default=False)
    action_url = StringField(max_length=500)
    
    meta = {
        'collection': 'notifications',
        'indexes': [
            ('user_id', 'is_read', 'created_at'),
            'user_id',
            'notification_type',
            'created_at'
        ]
    }


# ========================
# MODERATION MODELS
# ========================

class Report(BaseDocument):
    """Content report for moderation.
    
    Attributes:
        reporter_id: User who filed the report
        reported_user_id: User being reported (optional)
        target_type: Type of content (Review, Post, Comment)
        target_id: ID of reported content
        reason: Reason for report ('spam', 'harassment', 'inappropriate', etc.)
        description: Additional description
        status: Report status ('pending', 'reviewed', 'actioned', 'dismissed')
        reviewed_by: Moderator who reviewed
        reviewed_at: When review occurred
    """
    
    reporter_id = ReferenceField('User', required=True)
    reported_user_id = ReferenceField('User')
    target_type = StringField(required=True)  # Review, Post, Comment
    target_id = StringField(required=True)
    reason = StringField(
        choices=['spam', 'harassment', 'inappropriate', 'copyright', 'other'],
        required=True
    )
    description = StringField(max_length=2000)
    status = StringField(
        choices=['pending', 'reviewed', 'actioned', 'dismissed'],
        default='pending'
    )
    reviewed_by = ReferenceField('User')
    reviewed_at = DateTimeField()
    
    meta = {
        'collection': 'reports',
        'indexes': [
            'reporter_id',
            'reported_user_id',
            'target_type',
            'status',
            'created_at'
        ]
    }
