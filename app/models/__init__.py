"""Database initialization and base model setup."""

from datetime import datetime
from typing import Any, Dict

# Import BaseDocument from community to avoid circular imports
from app.models.community import BaseDocument

# Import all models to ensure they are registered with MongoEngine
from app.models.user import User
from app.models.book import Book
from app.models.reading import ReadingProgress
from app.models.subscription import Subscription
from app.models.payment import Payment
from app.models.community import (
    UserProfile, UserFollow, UserBlock,
    Review, ReviewLike, ReviewComment,
    Post, PostLike, PostComment,
    BookClub, BookClubMember, BookClubBook, BookClubDiscussion,
    ReadingChallenge, ChallengeParticipant,
    ActivityFeed, Notification,
    Report
)
