"""Custom exceptions for the application."""


class AppException(Exception):
    """Base application exception."""
    
    def __init__(self, message: str, status_code: int = 400, payload: dict | None = None):
        """Initialize exception.
        
        Args:
            message: Error message
            status_code: HTTP status code
            payload: Additional error data
        """
        super().__init__()
        self.message = message
        self.status_code = status_code
        self.payload = payload
    
    def to_dict(self) -> dict:
        """Convert exception to dictionary.
        
        Returns:
            Dictionary representation of exception
        """
        rv = {"error": self.message}
        if self.payload:
            rv.update(self.payload)
        return rv


class ValidationError(AppException):
    """Validation error exception."""
    
    def __init__(self, message: str, payload: dict | None = None):
        """Initialize validation error.
        
        Args:
            message: Error message
            payload: Additional error data
        """
        super().__init__(message, status_code=400, payload=payload)


class AuthenticationError(AppException):
    """Authentication error exception."""
    
    def __init__(self, message: str = "Authentication failed"):
        """Initialize authentication error.
        
        Args:
            message: Error message
        """
        super().__init__(message, status_code=401)


class AuthorizationError(AppException):
    """Authorization error exception."""
    
    def __init__(self, message: str = "Access denied"):
        """Initialize authorization error.
        
        Args:
            message: Error message
        """
        super().__init__(message, status_code=403)


class PermissionError(AppException):
    """Permission denied exception."""
    
    def __init__(self, message: str = "Permission denied"):
        """Initialize permission error.
        
        Args:
            message: Error message
        """
        super().__init__(message, status_code=403)


class NotFoundError(AppException):
    """Resource not found exception."""
    
    def __init__(self, resource: str, resource_id: str | None = None):
        """Initialize not found error.
        
        Args:
            resource: Resource type
            resource_id: Resource identifier
        """
        message = f"{resource} not found"
        if resource_id:
            message += f" (ID: {resource_id})"
        super().__init__(message, status_code=404)


class ConflictError(AppException):
    """Resource conflict exception."""
    
    def __init__(self, message: str):
        """Initialize conflict error.
        
        Args:
            message: Error message
        """
        super().__init__(message, status_code=409)


class RateLimitError(AppException):
    """Rate limit exceeded exception."""
    
    def __init__(self, message: str = "Rate limit exceeded"):
        """Initialize rate limit error.
        
        Args:
            message: Error message
        """
        super().__init__(message, status_code=429)


class PaymentError(AppException):
    """Payment processing error."""
    
    def __init__(self, message: str):
        """Initialize payment error.
        
        Args:
            message: Error message
        """
        super().__init__(message, status_code=402)
