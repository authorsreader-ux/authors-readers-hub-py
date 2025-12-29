"""Reading progress and user interaction models."""

from app.models import BaseDocument
from mongoengine import StringField, IntField, FloatField, BooleanField, DateTimeField, ListField
from datetime import datetime
from typing import Optional


class ReadingProgress(BaseDocument):
    """Reading progress tracking model.
    
    Attributes:
        user_id: User ID reference
        book_id: Book ID reference
        current_page: Current page number
        total_pages: Total pages in book
        percentage_read: Reading progress percentage
        last_read: Last read timestamp
        is_finished: Whether book is finished
    """
    
    user_id = StringField(required=True)
    book_id = StringField(required=True)
    current_page = IntField(default=0)
    total_pages = IntField()
    percentage_read = FloatField(default=0.0)
    last_read = DateTimeField(default=datetime.utcnow)
    is_finished = BooleanField(default=False)
    
    meta = {
        'collection': 'reading_progress',
        'indexes': [
            ('user_id', 'book_id'),  # Composite index
            'user_id',
            'book_id',
            'is_finished'
        ]
    }
    
    def update_progress(self, page: int, total: int) -> None:
        """Update reading progress.
        
        Args:
            page: Current page number
            total: Total pages in book
        """
        self.current_page = page
        self.total_pages = total
        self.percentage_read = (page / total * 100) if total > 0 else 0
        self.last_read = datetime.utcnow()
        self.is_finished = page >= total
        self.updated_at = datetime.utcnow()
    
    def get_reading_time_estimate(self, words_per_minute: int = 250) -> int:
        """Estimate remaining reading time.
        
        Args:
            words_per_minute: Average reading speed
            
        Returns:
            Estimated remaining time in minutes
        """
        remaining_pages = max(0, self.total_pages - self.current_page)
        words_per_page = 250  # Average words per page
        return (remaining_pages * words_per_page) // words_per_minute


class Bookmark(BaseDocument):
    """Bookmark model for marked pages.
    
    Attributes:
        user_id: User ID reference
        book_id: Book ID reference
        page_number: Bookmarked page number
        note: Optional user note
    """
    
    user_id = StringField(required=True)
    book_id = StringField(required=True)
    page_number = IntField(required=True)
    note = StringField()
    
    meta = {
        'collection': 'bookmarks',
        'indexes': [
            ('user_id', 'book_id'),
            'user_id',
            'book_id'
        ]
    }


class Review(BaseDocument):
    """Review and rating model.
    
    Attributes:
        user_id: User ID reference
        book_id: Book ID reference
        rating: Rating value (1-5)
        title: Review title
        content: Review content
        helpful_count: Number of helpful votes
    """
    
    user_id = StringField(required=True)
    book_id = StringField(required=True)
    rating = IntField(required=True, min_value=1, max_value=5)
    title = StringField(max_length=255)
    content = StringField()
    helpful_count = IntField(default=0)
    
    meta = {
        'collection': 'reviews',
        'indexes': [
            ('user_id', 'book_id'),
            'user_id',
            'book_id',
            'created_at'
        ]
    }


class ReadingList(BaseDocument):
    """Reading list model for book collections.
    
    Attributes:
        user_id: User ID reference
        name: List name
        description: List description
        book_ids: List of book IDs in this list
        is_public: Whether list is publicly visible
    """
    
    user_id = StringField(required=True)
    name = StringField(required=True, max_length=255)
    description = StringField()
    book_ids = ListField(StringField(), default=[])
    is_public = BooleanField(default=False)
    
    meta = {
        'collection': 'reading_lists',
        'indexes': [
            'user_id',
            'is_public'
        ]
    }
