"""Input validation utilities."""

import re
from typing import Any, Optional
from app.utils.exceptions import ValidationError


class Validator:
    """Input validation utility class."""
    
    @staticmethod
    def validate_email(email: str) -> bool:
        """Validate email format.
        
        Args:
            email: Email address to validate
            
        Returns:
            True if email is valid
            
        Raises:
            ValidationError: If email is invalid
        """
        pattern = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
        if not re.match(pattern, email):
            raise ValidationError("Invalid email format")
        return True
    
    @staticmethod
    def validate_password(password: str) -> bool:
        """Validate password strength.
        
        Requirements:
        - At least 8 characters
        - At least one uppercase letter
        - At least one lowercase letter
        - At least one digit
        - At least one special character
        
        Args:
            password: Password to validate
            
        Returns:
            True if password meets requirements
            
        Raises:
            ValidationError: If password doesn't meet requirements
        """
        if len(password) < 8:
            raise ValidationError("Password must be at least 8 characters long")
        if not re.search(r"[A-Z]", password):
            raise ValidationError("Password must contain at least one uppercase letter")
        if not re.search(r"[a-z]", password):
            raise ValidationError("Password must contain at least one lowercase letter")
        if not re.search(r"\d", password):
            raise ValidationError("Password must contain at least one digit")
        if not re.search(r"[!@#$%^&*(),.?\":{}|<>]", password):
            raise ValidationError("Password must contain at least one special character")
        return True
    
    @staticmethod
    def validate_username(username: str) -> bool:
        """Validate username format.
        
        Requirements:
        - 3-30 characters
        - Only alphanumeric and underscore
        - Cannot start with a number
        
        Args:
            username: Username to validate
            
        Returns:
            True if username is valid
            
        Raises:
            ValidationError: If username is invalid
        """
        if len(username) < 3 or len(username) > 30:
            raise ValidationError("Username must be between 3 and 30 characters")
        if not re.match(r"^[a-zA-Z_][a-zA-Z0-9_]*$", username):
            raise ValidationError("Username can only contain letters, numbers, and underscores, and must start with a letter or underscore")
        return True
    
    @staticmethod
    def validate_rating(rating: int) -> bool:
        """Validate book rating.
        
        Args:
            rating: Rating value
            
        Returns:
            True if rating is valid (1-5)
            
        Raises:
            ValidationError: If rating is invalid
        """
        if not isinstance(rating, int) or rating < 1 or rating > 5:
            raise ValidationError("Rating must be an integer between 1 and 5")
        return True
    
    @staticmethod
    def validate_string_length(value: str, min_length: int = 1, max_length: int = 255, field_name: str = "Field") -> bool:
        """Validate string length.
        
        Args:
            value: String to validate
            min_length: Minimum length
            max_length: Maximum length
            field_name: Field name for error message
            
        Returns:
            True if valid
            
        Raises:
            ValidationError: If invalid
        """
        if len(value) < min_length or len(value) > max_length:
            raise ValidationError(f"{field_name} must be between {min_length} and {max_length} characters")
        return True
    
    @staticmethod
    def validate_positive_number(value: float | int, field_name: str = "Value") -> bool:
        """Validate positive number.
        
        Args:
            value: Number to validate
            field_name: Field name for error message
            
        Returns:
            True if valid
            
        Raises:
            ValidationError: If not positive
        """
        if not isinstance(value, (int, float)) or value <= 0:
            raise ValidationError(f"{field_name} must be a positive number")
        return True
