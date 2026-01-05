"""Authentication service for user login and registration."""

from app.models.user import User
from app.models.subscription import Subscription, SubscriptionTier
from app.utils.exceptions import ValidationError, ConflictError, AuthenticationError
from app.utils.validators import Validator
from app.utils.logger import get_logger
from datetime import datetime

logger = get_logger(__name__)


class AuthService:
    """Service for authentication operations."""
    
    @staticmethod
    def register_user(username: str, email: str, password: str, first_name: str = "", last_name: str = "", user_role: str = "free", author_code: str = None) -> User:
        """Register a new user.
        
        Args:
            username: Unique username
            email: User email
            password: Plain text password
            first_name: User's first name
            last_name: User's last name
            user_role: User role (free, subscriber, author)
            author_code: Author verification code for verified authors
            
        Returns:
            Created user instance
            
        Raises:
            ValidationError: If input is invalid
            ConflictError: If user already exists
        """
        # Validate inputs
        Validator.validate_username(username)
        Validator.validate_email(email)
        Validator.validate_password(password)
        
        # Check if user exists
        if User.objects(username=username).first():
            raise ConflictError("Username already exists")
        if User.objects(email=email).first():
            raise ConflictError("Email already registered")
        
        # Verify author code if user role is author
        is_verified_author = False
        if user_role == "author":
            if not author_code or author_code != "AUTHOR_VERIFIED_2026":  # Simple verification code
                raise ValidationError("Invalid author verification code")
            is_verified_author = True
        
        # Create user
        user = User(
            username=username,
            email=email,
            first_name=first_name,
            last_name=last_name,
            user_role=user_role,
            is_verified_author=is_verified_author,
        )
        user.set_password(password)
        user.save()
        
        # Create subscription based on role
        subscription_tier = SubscriptionTier.PREMIUM.value if user_role == "subscriber" else SubscriptionTier.FREE.value
        subscription = Subscription(
            user_id=str(user.id),
            tier=subscription_tier,
            status="active",
        )
        subscription.save()
        
        logger.info(f"User registered: {username} (role: {user_role})")
        return user
    
    @staticmethod
    def authenticate_user(username: str, password: str) -> User:
        """Authenticate user with username and password.
        
        Args:
            username: Username
            password: Plain text password
            
        Returns:
            Authenticated user instance
            
        Raises:
            AuthenticationError: If credentials are invalid
        """
        user = User.objects(username=username).first()
        
        if not user or not user.check_password(password):
            logger.warning(f"Failed login attempt for username: {username}")
            raise AuthenticationError("Invalid username or password")
        
        if not user.is_active:
            raise AuthenticationError("Account is inactive")
        
        # Update last login
        user.last_login = datetime.utcnow()
        user.save()
        
        logger.info(f"User authenticated: {username}")
        return user
    
    @staticmethod
    def change_password(user: User, old_password: str, new_password: str) -> None:
        """Change user password.
        
        Args:
            user: User instance
            old_password: Current password
            new_password: New password
            
        Raises:
            AuthenticationError: If old password is incorrect
            ValidationError: If new password is invalid
        """
        if not user.check_password(old_password):
            raise AuthenticationError("Current password is incorrect")
        
        Validator.validate_password(new_password)
        
        if old_password == new_password:
            raise ValidationError("New password must be different from current password")
        
        user.set_password(new_password)
        user.save()
        logger.info(f"Password changed for user: {user.username}")
    
    @staticmethod
    def reset_password(user: User, new_password: str) -> None:
        """Reset user password (admin operation).
        
        Args:
            user: User instance
            new_password: New password
            
        Raises:
            ValidationError: If new password is invalid
        """
        Validator.validate_password(new_password)
        user.set_password(new_password)
        user.save()
        logger.info(f"Password reset for user: {user.username}")
