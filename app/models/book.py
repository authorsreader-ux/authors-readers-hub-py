"""Book model for eBook library management."""

from app.models import BaseDocument
from mongoengine import StringField, FloatField, IntField, BooleanField, DateTimeField, DateField, ReferenceField, ListField
from datetime import datetime
from typing import Optional


class Author(BaseDocument):
    """Author model for book authors.
    
    Attributes:
        name: Author name
        biography: Author biography
        website: Author website
    """
    
    name = StringField(required=True, max_length=255)
    biography = StringField()
    website = StringField(max_length=255)
    
    meta = {
        'collection': 'authors',
        'indexes': ['name']
    }


class Book(BaseDocument):
    """Book model for eBook catalog.
    
    Attributes:
        title: Book title
        author_id: Reference to author
        description: Book description
        genre: Book genre/category
        cover_image_url: URL to book cover image
        file_path: Path to eBook file (PDF/EPUB)
        file_size: File size in bytes
        file_format: File format (pdf, epub, mobi)
        isbn: ISBN identifier
        publication_date: Date of publication
        language: Book language
        pages: Number of pages
        rating: Average rating (0-5)
        rating_count: Number of ratings
        is_published: Whether book is published
    """
    
    title = StringField(required=True, max_length=255)
    author_id = StringField(required=True)  # Reference to Author's id
    author_name = StringField()  # Denormalized for faster queries
    description = StringField()
    genre = StringField(max_length=80)
    cover_image_url = StringField(max_length=255)
    file_path = StringField(required=True, max_length=255)
    file_size = IntField()
    file_format = StringField(default="pdf", max_length=20)
    isbn = StringField(unique=True, sparse=True, max_length=20)
    publication_date = DateField()
    language = StringField(default="en", max_length=20)
    pages = IntField()
    rating = FloatField(default=0.0)
    rating_count = IntField(default=0)
    is_published = BooleanField(default=True)
    
    meta = {
        'collection': 'books',
        'indexes': ['title', 'author_id', 'genre', 'isbn', 'created_at']
    }
    
    def get_average_rating(self) -> float:
        """Calculate average rating.
        
        Returns:
            Average rating or 0.0 if no reviews
        """
        if self.rating_count == 0:
            return 0.0
        return self.rating
    
    def add_review_rating(self, rating: float) -> None:
        """Add a review rating and update average.
        
        Args:
            rating: Rating value (1-5)
        """
        self.rating = (self.rating * self.rating_count + rating) / (self.rating_count + 1)
        self.rating_count += 1
        self.updated_at = datetime.utcnow()
