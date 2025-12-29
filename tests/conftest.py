"""Test fixtures and configuration."""

import pytest
from app import create_app
from app.models import db
from config.config import TestingConfig


@pytest.fixture
def app():
    """Create application for testing.
    
    Yields:
        Flask test app
    """
    app = create_app("testing")
    app.config.from_object(TestingConfig)
    
    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    """Create test client.
    
    Args:
        app: Flask test app
        
    Returns:
        Flask test client
    """
    return app.test_client()


@pytest.fixture
def runner(app):
    """Create CLI runner.
    
    Args:
        app: Flask test app
        
    Returns:
        CLI test runner
    """
    return app.test_cli_runner()


@pytest.fixture
def test_user(app):
    """Create test user.
    
    Args:
        app: Flask test app
        
    Returns:
        Test user instance
    """
    from app.models.user import User
    from app.models.subscription import Subscription, SubscriptionTier
    
    with app.app_context():
        subscription = Subscription(tier=SubscriptionTier.FREE.value)
        user = User(
            username="testuser",
            email="test@example.com",
            first_name="Test",
            last_name="User",
            subscription=subscription,
        )
        user.set_password("TestPassword123!")
        
        db.session.add(subscription)
        db.session.add(user)
        db.session.commit()
        
        return user
