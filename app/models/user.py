"""User model for authentication and profile management."""

from app.models import BaseDocument
from mongoengine import StringField, EmailField, BooleanField, DateTimeField, ReferenceField, ListField
from datetime import datetime
from bcrypt import hashpw, gensalt, checkpw
from typing import Optional


class User(BaseDocument):
    """User model for authentication and account management.
    
    Attributes:
        username: Unique username for login
        email: User email address
        password_hash: Bcrypt hashed password
        first_name: User's first name
        last_name: User's last name
        avatar_url: URL to user's profile picture
        is_active: Whether account is active
        is_admin: Whether user has admin privileges
        last_login: Last login timestamp
    """
    
    username = StringField(required=True, unique=True, max_length=80)
    email = EmailField(required=True, unique=True)
    password_hash = StringField(required=True)
    first_name = StringField(max_length=80)
    last_name = StringField(max_length=80)
    avatar_url = StringField(max_length=255)
    is_active = BooleanField(default=True)
    is_admin = BooleanField(default=False)
    is_verified_author = BooleanField(default=False)
    user_role = StringField(default="free", max_length=20)  # free, subscriber, author
    last_login = DateTimeField()
    
    meta = {
        'collection': 'users',
        'indexes': ['username', 'email', 'created_at']
    }
    
    def set_password(self, password: str) -> None:
        """Hash and set user password.
        
        Args:
            password: Plain text password to hash
        """
        self.password_hash = hashpw(password.encode("utf-8"), gensalt()).decode("utf-8")
    
    def check_password(self, password: str) -> bool:
        """Verify password against hash.
        
        Args:
            password: Plain text password to verify
            
        Returns:
            True if password matches, False otherwise
        """
        return checkpw(password.encode("utf-8"), self.password_hash.encode("utf-8"))
    
    def get_full_name(self) -> str:
        """Get user's full name.
        
        Returns:
            Full name or username if name not set
        """
        if self.first_name and self.last_name:
            return f"{self.first_name} {self.last_name}"
        return self.username
    
    def to_dict(self) -> dict:
        """Convert user to dictionary, excluding sensitive data.
        
        Returns:
            Dictionary representation of user
        """
        data = super().to_dict()
        data.pop("password_hash", None)
        return data
