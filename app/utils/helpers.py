"""Helper utility functions."""

from typing import Any, Dict, List
from functools import wraps
from flask import request, jsonify
from datetime import datetime
import hashlib
import secrets


def paginate_query(query, page: int = 1, per_page: int = 20) -> Dict[str, Any]:
    """Paginate database query results.
    
    Args:
        query: SQLAlchemy query object
        page: Page number (1-indexed)
        per_page: Items per page
        
    Returns:
        Dictionary with paginated results and metadata
    """
    paginated = query.paginate(page=page, per_page=per_page, error_out=False)
    return {
        "items": [item.to_dict() for item in paginated.items],
        "total": paginated.total,
        "pages": paginated.pages,
        "current_page": page,
        "per_page": per_page,
        "has_next": paginated.has_next,
        "has_prev": paginated.has_prev,
    }


def generate_token(length: int = 32) -> str:
    """Generate secure random token.
    
    Args:
        length: Token length
        
    Returns:
        Random token string
    """
    return secrets.token_urlsafe(length)


def hash_password_additional(password: str) -> str:
    """Create additional hash of password (for security audits).
    
    Args:
        password: Password to hash
        
    Returns:
        SHA256 hash of password
    """
    return hashlib.sha256(password.encode()).hexdigest()


def serialize_datetime(dt: datetime) -> str:
    """Serialize datetime to ISO format string.
    
    Args:
        dt: Datetime object
        
    Returns:
        ISO format string
    """
    return dt.isoformat() if dt else None


def is_valid_file_extension(filename: str, allowed_extensions: set) -> bool:
    """Check if file has allowed extension.
    
    Args:
        filename: Filename to check
        allowed_extensions: Set of allowed extensions
        
    Returns:
        True if extension is allowed
    """
    return "." in filename and filename.rsplit(".", 1)[1].lower() in allowed_extensions


def format_file_size(size_bytes: int) -> str:
    """Format bytes to human-readable size.
    
    Args:
        size_bytes: Size in bytes
        
    Returns:
        Formatted size string
    """
    for unit in ["B", "KB", "MB", "GB"]:
        if size_bytes < 1024.0:
            return f"{size_bytes:.2f} {unit}"
        size_bytes /= 1024.0
    return f"{size_bytes:.2f} TB"


def calculate_reading_stats(reading_progress_list: List) -> Dict[str, Any]:
    """Calculate reading statistics from progress list.
    
    Args:
        reading_progress_list: List of reading progress objects
        
    Returns:
        Dictionary with reading statistics
    """
    if not reading_progress_list:
        return {
            "total_books": 0,
            "finished_books": 0,
            "in_progress_books": 0,
            "average_progress": 0,
            "total_pages_read": 0,
        }
    
    finished = sum(1 for rp in reading_progress_list if rp.is_finished)
    in_progress = len(reading_progress_list) - finished
    total_pages = sum(rp.current_page for rp in reading_progress_list)
    avg_progress = sum(rp.percentage_read for rp in reading_progress_list) / len(reading_progress_list)
    
    return {
        "total_books": len(reading_progress_list),
        "finished_books": finished,
        "in_progress_books": in_progress,
        "average_progress": round(avg_progress, 2),
        "total_pages_read": total_pages,
    }
