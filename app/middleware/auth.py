"""Authentication and authorization middleware."""

from functools import wraps
from flask import request, jsonify, g
from flask_jwt_extended import verify_jwt_in_request, get_jwt_identity, get_jwt
from typing import Callable, Optional
from app.models.user import User
from app.utils.exceptions import AuthenticationError, AuthorizationError
from app.utils.logger import get_logger

logger = get_logger(__name__)


def token_required(fn: Callable) -> Callable:
    """Decorator to require valid JWT token.
    
    Args:
        fn: Flask route function
        
    Returns:
        Decorated function
    """
    @wraps(fn)
    def decorated(*args, **kwargs):
        try:
            verify_jwt_in_request()
            user_id = get_jwt_identity()
            user = User.query.get(user_id)
            
            if not user or not user.is_active:
                raise AuthenticationError("User not found or inactive")
            
            g.user = user
            return fn(*args, **kwargs)
        except Exception as e:
            logger.warning(f"Authentication failed: {str(e)}")
            raise AuthenticationError("Authentication failed")
    
    return decorated


def admin_required(fn: Callable) -> Callable:
    """Decorator to require admin privileges.
    
    Args:
        fn: Flask route function
        
    Returns:
        Decorated function
    """
    @wraps(fn)
    def decorated(*args, **kwargs):
        try:
            verify_jwt_in_request()
            user_id = get_jwt_identity()
            user = User.query.get(user_id)
            
            if not user or not user.is_admin:
                raise AuthorizationError("Admin privileges required")
            
            g.user = user
            return fn(*args, **kwargs)
        except Exception as e:
            logger.warning(f"Authorization failed: {str(e)}")
            raise AuthorizationError("Admin privileges required")
    
    return decorated


def subscription_required(tier: Optional[str] = None) -> Callable:
    """Decorator to require active subscription.
    
    Args:
        tier: Required subscription tier (premium, enterprise)
        
    Returns:
        Decorator function
    """
    def decorator(fn: Callable) -> Callable:
        @wraps(fn)
        def decorated(*args, **kwargs):
            user_id = get_jwt_identity()
            user = User.query.get(user_id)
            
            if not user or not user.subscription:
                raise AuthenticationError("No active subscription")
            
            if not user.subscription.is_subscription_active():
                raise AuthenticationError("Subscription expired or inactive")
            
            if tier and user.subscription.tier != tier:
                raise AuthorizationError(f"Subscription tier '{tier}' required")
            
            return fn(*args, **kwargs)
        return decorated
    
    return decorator


def optional_user(fn: Callable) -> Callable:
    """Decorator to optionally load authenticated user.
    
    Args:
        fn: Flask route function
        
    Returns:
        Decorated function
    """
    @wraps(fn)
    def decorated(*args, **kwargs):
        try:
            verify_jwt_in_request(optional=True)
            user_id = get_jwt_identity()
            if user_id:
                user = User.query.get(user_id)
                if user and user.is_active:
                    g.user = user
                else:
                    g.user = None
            else:
                g.user = None
        except:
            g.user = None
        
        return fn(*args, **kwargs)
    
    return decorated
