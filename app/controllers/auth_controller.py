"""Authentication API endpoints."""

from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token, create_refresh_token, jwt_required, get_jwt_identity
from app.services.auth_service import AuthService
from app.utils.exceptions import AppException, ValidationError
from app.utils.logger import get_logger

logger = get_logger(__name__)

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")


@auth_bp.route("/register", methods=["POST"])
def register():
    """Register a new user.
    
    Expected JSON:
        {
            "username": "john_doe",
            "email": "john@example.com",
            "password": "SecurePass123!",
            "first_name": "John",
            "last_name": "Doe",
            "user_role": "free|subscriber|author",
            "author_code": "code_if_author"
        }
    
    Returns:
        User data and access token
    """
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ["username", "email", "password"]
        for field in required_fields:
            if not data.get(field):
                raise ValidationError(f"Missing required field: {field}")
        
        user = AuthService.register_user(
            username=data["username"],
            email=data["email"],
            password=data["password"],
            first_name=data.get("first_name", ""),
            last_name=data.get("last_name", ""),
            user_role=data.get("user_role", "free"),
            author_code=data.get("author_code"),
        )
        
        access_token = create_access_token(identity=user.id)
        refresh_token = create_refresh_token(identity=user.id)
        
        return jsonify({
            "message": "User registered successfully",
            "user": user.to_dict(),
            "user_role": user.user_role,
            "access_token": access_token,
            "refresh_token": refresh_token,
        }), 201
    
    except AppException as e:
        return jsonify(e.to_dict()), e.status_code
    except Exception as e:
        logger.error(f"Registration error: {str(e)}")
        return jsonify({"error": "Registration failed"}), 500


@auth_bp.route("/login", methods=["POST"])
def login():
    """Authenticate user and return tokens.
    
    Expected JSON:
        {
            "email": "john@example.com or username",
            "password": "SecurePass123!"
        }
    
    Returns:
        User data and access token
    """
    try:
        data = request.get_json()
        
        if not data.get("email") or not data.get("password"):
            raise ValidationError("Email/username and password are required")
        
        user = AuthService.authenticate_user(
            username=data["email"],
            password=data["password"],
        )
        
        access_token = create_access_token(identity=user.id)
        refresh_token = create_refresh_token(identity=user.id)
        
        return jsonify({
            "message": "Login successful",
            "user": user.to_dict(),
            "user_role": user.user_role,
            "access_token": access_token,
            "refresh_token": refresh_token,
        }), 200
    
    except AppException as e:
        return jsonify(e.to_dict()), e.status_code
    except Exception as e:
        logger.error(f"Login error: {str(e)}")
        return jsonify({"error": "Login failed"}), 500


@auth_bp.route("/refresh", methods=["POST"])
@jwt_required(refresh=True)
def refresh():
    """Refresh access token using refresh token.
    
    Returns:
        New access token
    """
    user_id = get_jwt_identity()
    access_token = create_access_token(identity=user_id)
    
    return jsonify({
        "access_token": access_token,
    }), 200


@auth_bp.route("/change-password", methods=["POST"])
@jwt_required()
def change_password():
    """Change user password.
    
    Expected JSON:
        {
            "old_password": "OldPass123!",
            "new_password": "NewPass456!"
        }
    
    Returns:
        Success message
    """
    try:
        from app.models.user import User
        
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user:
            raise ValidationError("User not found")
        
        data = request.get_json()
        
        if not data.get("old_password") or not data.get("new_password"):
            raise ValidationError("Old password and new password are required")
        
        AuthService.change_password(
            user=user,
            old_password=data["old_password"],
            new_password=data["new_password"],
        )
        
        return jsonify({"message": "Password changed successfully"}), 200
    
    except AppException as e:
        return jsonify(e.to_dict()), e.status_code
    except Exception as e:
        logger.error(f"Password change error: {str(e)}")
        return jsonify({"error": "Password change failed"}), 500
