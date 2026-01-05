"""Reading tracking service."""

from app.models.reading import ReadingProgress, Bookmark, ReadingList
from app.models.book import Book
from app.models.user import User
from app.utils.exceptions import NotFoundError, ValidationError, AuthorizationError
from app.utils.logger import get_logger
from datetime import datetime

logger = get_logger(__name__)


class ReadingService:
    """Service for reading progress and tracking."""
    
    @staticmethod
    def get_or_create_reading_progress(user_id: str, book_id: str) -> ReadingProgress:
        """Get or create reading progress record.
        
        Args:
            user_id: User ID
            book_id: Book ID
            
        Returns:
            Reading progress instance
            
        Raises:
            NotFoundError: If book doesn't exist
        """
        book = Book.objects(id=book_id).first()
        if not book:
            raise NotFoundError("Book", book_id)
        
        progress = ReadingProgress.objects(user_id=user_id, book_id=book_id).first()
        
        if not progress:
            progress = ReadingProgress(
                user_id=user_id,
                book_id=book_id,
                total_pages=book.pages,
            )
            progress.save()
        
        return progress
    
    @staticmethod
    def update_reading_progress(user_id: str, book_id: str, page: int) -> ReadingProgress:
        """Update reading progress.
        
        Args:
            user_id: User ID
            book_id: Book ID
            page: Current page number
            
        Returns:
            Updated reading progress
        """
        progress = ReadingService.get_or_create_reading_progress(user_id, book_id)
        
        if page < 0:
            raise ValidationError("Page number cannot be negative")
        
        progress.update_progress(page, progress.total_pages or 0)
        progress.save()
        
        logger.info(f"Reading progress updated for user {user_id}: {page} pages")
        return progress
    
    @staticmethod
    def add_bookmark(user_id: str, book_id: str, page_number: int, note: str = "") -> Bookmark:
        """Add a bookmark to a book.
        
        Args:
            user_id: User ID
            book_id: Book ID
            page_number: Page to bookmark
            note: Optional bookmark note
            
        Returns:
            Created bookmark
        """
        bookmark = Bookmark(
            user_id=user_id,
            book_id=book_id,
            page_number=page_number,
            note=note,
        )
        bookmark.save()
        
        logger.info(f"Bookmark added for user {user_id} on book {book_id}")
        return bookmark
    
    @staticmethod
    def get_bookmarks(user_id: str, book_id: str):
        """Get bookmarks for a book.
        
        Args:
            user_id: User ID
            book_id: Book ID
            
        Returns:
            List of bookmarks
        """
        bookmarks = Bookmark.objects(user_id=user_id, book_id=book_id).order_by('page_number')
        return [b.to_dict() for b in bookmarks]
    
    @staticmethod
    def delete_bookmark(user_id: str, bookmark_id: str) -> None:
        """Delete a bookmark.
        
        Args:
            user_id: User ID
            bookmark_id: Bookmark ID
            
        Raises:
            NotFoundError: If bookmark not found
            AuthorizationError: If user doesn't own bookmark
        """
        bookmark = Bookmark.objects(id=bookmark_id).first()
        if not bookmark:
            raise NotFoundError("Bookmark", bookmark_id)
        
        if bookmark.user_id != user_id:
            raise AuthorizationError("You don't have permission to delete this bookmark")
        
        bookmark.delete()
        logger.info(f"Bookmark deleted: {bookmark_id}")
    
    @staticmethod
    def create_reading_list(user_id: str, name: str, description: str = "", is_public: bool = False) -> ReadingList:
        """Create a reading list.
        
        Args:
            user_id: User ID
            name: List name
            description: List description
            is_public: Whether list is public
            
        Returns:
            Created reading list
        """
        reading_list = ReadingList(
            user_id=user_id,
            name=name,
            description=description,
            is_public=is_public,
        )
        reading_list.save()
        
        logger.info(f"Reading list created: {name} for user {user_id}")
        return reading_list
    
    @staticmethod
    def add_book_to_list(user_id: str, list_id: str, book_id: str) -> ReadingList:
        """Add a book to reading list.
        
        Args:
            user_id: User ID
            list_id: Reading list ID
            book_id: Book ID
            
        Returns:
            Updated reading list
            
        Raises:
            NotFoundError: If list or book not found
            AuthorizationError: If user doesn't own list
        """
        reading_list = ReadingList.objects(id=list_id).first()
        if not reading_list:
            raise NotFoundError("Reading List", list_id)
        
        if reading_list.user_id != user_id:
            raise AuthorizationError("You don't have permission to modify this list")
        
        book = Book.objects(id=book_id).first()
        if not book:
            raise NotFoundError("Book", book_id)
        
        if book_id not in reading_list.book_ids:
            reading_list.book_ids.append(book_id)
            reading_list.save()
        
        logger.info(f"Book {book_id} added to list {list_id}")
        return reading_list
    
    @staticmethod
    def get_reading_list(list_id: str):
        """Get reading list with books.
        
        Args:
            list_id: Reading list ID
            
        Returns:
            Reading list data
            
        Raises:
            NotFoundError: If list not found
        """
        reading_list = ReadingList.objects(id=list_id).first()
        if not reading_list:
            raise NotFoundError("Reading List", list_id)
        
        # Fetch book details
        books = Book.objects(id__in=reading_list.book_ids)
        
        data = reading_list.to_dict()
        data['books'] = [b.to_dict() for b in books]
        
        return data
    
    @staticmethod
    def get_user_reading_lists(user_id: str):
        """Get all reading lists for user.
        
        Args:
            user_id: User ID
            
        Returns:
            List of reading lists
        """
        lists = ReadingList.objects(user_id=user_id)
        return [l.to_dict() for l in lists]
    
    @staticmethod
    def get_reading_progress(user_id: str, book_id: str):
        """Get reading progress for a specific book.
        
        Args:
            user_id: User ID
            book_id: Book ID
            
        Returns:
            Reading progress data or None
        """
        progress = ReadingProgress.objects(user_id=user_id, book_id=book_id).first()
        return progress.to_dict() if progress else None
    
    @staticmethod
    def get_user_stats(user_id: str):
        """Get user's reading statistics.
        
        Args:
            user_id: User ID
            
        Returns:
            Dictionary with reading stats
        """
        # Get all reading progress records
        all_progress = ReadingProgress.objects(user_id=user_id)
        
        # Calculate stats
        total_books_started = all_progress.count()
        books_completed = all_progress.filter(status='completed').count()
        books_in_progress = all_progress.filter(status='reading').count()
        
        # Calculate total pages read
        total_pages_read = sum(p.current_page for p in all_progress)
        
        # Get reading lists count
        lists_count = ReadingList.objects(user_id=user_id).count()
        
        # Get bookmarks count
        bookmarks_count = Bookmark.objects(user_id=user_id).count()
        
        return {
            'total_books_started': total_books_started,
            'books_completed': books_completed,
            'books_in_progress': books_in_progress,
            'total_pages_read': total_pages_read,
            'reading_lists': lists_count,
            'bookmarks': bookmarks_count
        }
    
    @staticmethod
    def get_recent_books(user_id: str, limit: int = 10):
        """Get user's recently accessed books.
        
        Args:
            user_id: User ID
            limit: Maximum number of books to return
            
        Returns:
            List of recent books with progress
        """
        recent_progress = ReadingProgress.objects(user_id=user_id).order_by('-updated_at').limit(limit)
        
        results = []
        for progress in recent_progress:
            book = Book.objects(id=progress.book_id).first()
            if book:
                book_data = book.to_dict()
                book_data['progress'] = progress.to_dict()
                results.append(book_data)
        
        return results
