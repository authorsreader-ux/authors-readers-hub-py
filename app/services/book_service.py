"""Book and library service."""

from app.models.book import Book, Author
from app.models.reading import Review, ReadingList, ReadingProgress
from app.utils.exceptions import NotFoundError, ValidationError
from app.utils.validators import Validator
from app.utils.logger import get_logger
from datetime import datetime
from mongoengine import Q

logger = get_logger(__name__)


class BookService:
    """Service for book operations."""
    
    @staticmethod
    def create_book(title: str, author_id: str, file_path: str, **kwargs) -> Book:
        """Create a new book.
        
        Args:
            title: Book title
            author_id: Author ID
            file_path: Path to eBook file
            **kwargs: Additional book attributes
            
        Returns:
            Created book instance
            
        Raises:
            ValidationError: If input is invalid
        """
        Validator.validate_string_length(title, min_length=1, max_length=255, field_name="Title")
        
        # Check author exists
        author = Author.objects(id=author_id).first()
        if not author:
            raise NotFoundError("Author", author_id)
        
        book = Book(
            title=title,
            author_id=str(author.id),
            author_name=author.name,
            file_path=file_path,
            **kwargs
        )
        
        book.save()
        
        logger.info(f"Book created: {title} by {author.name}")
        return book
    
    @staticmethod
    def search_books(query: str, page: int = 1, per_page: int = 20):
        """Search books by title, author, or genre.
        
        Args:
            query: Search query
            page: Page number
            per_page: Results per page
            
        Returns:
            Paginated search results
        """
        search_filter = Q(
            Q(title__icontains=query) |
            Q(description__icontains=query) |
            Q(genre__icontains=query) |
            Q(author_name__icontains=query)
        )
        
        total = Book.objects(search_filter).count()
        skip = (page - 1) * per_page
        books = Book.objects(search_filter).skip(skip).limit(per_page)
        
        return {
            "items": [book.to_dict() for book in books],
            "total": total,
            "pages": (total + per_page - 1) // per_page,
            "current_page": page,
        }
    
    @staticmethod
    def get_books_by_genre(genre: str, page: int = 1, per_page: int = 20):
        """Get books filtered by genre.
        
        Args:
            genre: Genre name
            page: Page number
            per_page: Results per page
            
        Returns:
            Paginated results
        """
        total = Book.objects(genre=genre, is_published=True).count()
        skip = (page - 1) * per_page
        books = Book.objects(genre=genre, is_published=True).skip(skip).limit(per_page)
        
        return {
            "items": [book.to_dict() for book in books],
            "total": total,
            "pages": (total + per_page - 1) // per_page,
            "genre": genre,
        }
    
    @staticmethod
    def get_popular_books(limit: int = 10):
        """Get most popular books by rating.
        
        Args:
            limit: Number of books to return
            
        Returns:
            List of popular books
        """
        return Book.objects(is_published=True).order_by('-rating', '-rating_count').limit(limit)
    
    @staticmethod
    def update_book(book_id: str, **updates) -> Book:
        """Update book details.
        
        Args:
            book_id: Book ID
            **updates: Fields to update
            
        Returns:
            Updated book
            
        Raises:
            NotFoundError: If book not found
        """
        book = Book.objects(id=book_id).first()
        if not book:
            raise NotFoundError("Book", book_id)
        
        book.update(**updates)
        book.save()
        
        logger.info(f"Book updated: {book.title}")
        return book


class AuthorService:
    """Service for author operations."""
    
    @staticmethod
    def create_author(name: str, **kwargs) -> Author:
        """Create a new author.
        
        Args:
            name: Author name
            **kwargs: Additional author attributes
            
        Returns:
            Created author instance
        """
        Validator.validate_string_length(name, min_length=1, max_length=255, field_name="Author name")
        
        author = Author(name=name, **kwargs)
        author.save()
        
        logger.info(f"Author created: {name}")
        return author
    
    @staticmethod
    def get_author_books(author_id: str, page: int = 1, per_page: int = 20):
        """Get all books by an author.
        
        Args:
            author_id: Author ID
            page: Page number
            per_page: Results per page
            
        Returns:
            Paginated books
        """
        author = Author.objects(id=author_id).first()
        if not author:
            raise NotFoundError("Author", author_id)
        
        total = Book.objects(author_id=str(author.id), is_published=True).count()
        skip = (page - 1) * per_page
        books = Book.objects(author_id=str(author.id), is_published=True).skip(skip).limit(per_page)
        
        return {
            "author": author.to_dict(),
            "books": [book.to_dict() for book in books],
            "total": total,
        }


class ReviewService:
    """Service for review operations."""
    
    @staticmethod
    def create_review(user_id: str, book_id: str, rating: int, title: str = "", content: str = "") -> Review:
        """Create a book review.
        
        Args:
            user_id: User ID
            book_id: Book ID
            rating: Rating (1-5)
            title: Review title
            content: Review content
            
        Returns:
            Created review
            
        Raises:
            ValidationError: If input invalid
        """
        Validator.validate_rating(rating)
        
        # Check if review already exists
        existing = Review.objects(user_id=user_id, book_id=book_id).first()
        if existing:
            raise ValidationError("You have already reviewed this book")
        
        book = Book.objects(id=book_id).first()
        if not book:
            raise NotFoundError("Book", book_id)
        
        review = Review(
            user_id=user_id,
            book_id=book_id,
            rating=rating,
            title=title,
            content=content,
        )
        
        # Update book rating
        book.add_review_rating(float(rating))
        book.save()
        
        review.save()
        
        logger.info(f"Review created for book {book.title} by user {user_id}")
        return review
    
    @staticmethod
    def get_book_reviews(book_id: str, page: int = 1, per_page: int = 10):
        """Get reviews for a book.
        
        Args:
            book_id: Book ID
            page: Page number
            per_page: Results per page
            
        Returns:
            Paginated reviews
        """
        total = Review.objects(book_id=book_id).count()
        skip = (page - 1) * per_page
        reviews = Review.objects(book_id=book_id).order_by('-created_at').skip(skip).limit(per_page)
        
        return {
            "book_id": book_id,
            "reviews": [review.to_dict() for review in reviews],
            "total": total,
        }
