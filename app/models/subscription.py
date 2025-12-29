"""Subscription model for subscription tier management."""

from app.models import BaseDocument
from mongoengine import StringField, FloatField, BooleanField, DateTimeField, IntField, DictField, ListField
from datetime import datetime, timedelta
from enum import Enum
from typing import Optional


class SubscriptionTier(str, Enum):
    """Subscription tier types."""
    
    FREE = "free"
    PREMIUM = "premium"
    ENTERPRISE = "enterprise"


class Subscription(BaseDocument):
    """Subscription model for user subscriptions.
    
    Attributes:
        user_id: User ID reference
        tier: Subscription tier (free, premium, enterprise)
        stripe_subscription_id: Stripe subscription ID
        status: Subscription status (active, cancelled, expired)
        start_date: Subscription start date
        end_date: Subscription end date
        renewal_date: Next renewal date
        is_active: Whether subscription is currently active
    """
    
    user_id = StringField(required=True, unique=True)
    tier = StringField(default=SubscriptionTier.FREE.value, max_length=20)
    stripe_subscription_id = StringField(unique=True, sparse=True)
    status = StringField(default="active", max_length=20)
    start_date = DateTimeField(default=datetime.utcnow)
    end_date = DateTimeField()
    renewal_date = DateTimeField()
    is_active = BooleanField(default=True)
    
    meta = {
        'collection': 'subscriptions',
        'indexes': ['user_id', 'tier', 'status', 'created_at']
    }
    
    def is_subscription_active(self) -> bool:
        """Check if subscription is currently active.
        
        Returns:
            True if subscription is active, False otherwise
        """
        if not self.is_active or self.status != "active":
            return False
        if self.end_date and datetime.utcnow() > self.end_date:
            return False
        return True
    
    def can_access_premium_content(self) -> bool:
        """Check if user can access premium content.
        
        Returns:
            True if subscription tier allows premium access
        """
        return self.is_subscription_active() and self.tier in (
            SubscriptionTier.PREMIUM.value,
            SubscriptionTier.ENTERPRISE.value,
        )
    
    def get_books_limit(self) -> int:
        """Get book reading limit based on tier.
        
        Returns:
            Maximum number of concurrent books
        """
        limits = {
            SubscriptionTier.FREE.value: 5,
            SubscriptionTier.PREMIUM.value: 50,
            SubscriptionTier.ENTERPRISE.value: None,  # Unlimited
        }
        return limits.get(self.tier, 5)
    
    def upgrade_tier(self, new_tier: str) -> None:
        """Upgrade subscription tier.
        
        Args:
            new_tier: New subscription tier
        """
        self.tier = new_tier
        self.updated_at = datetime.utcnow()
    
    def cancel(self) -> None:
        """Cancel subscription."""
        self.status = "cancelled"
        self.is_active = False
        self.end_date = datetime.utcnow()
        self.updated_at = datetime.utcnow()


class SubscriptionPlan(BaseDocument):
    """Subscription plan pricing model.
    
    Attributes:
        tier: Subscription tier
        name: Plan name
        description: Plan description
        price: Monthly price
        currency: Currency code (USD, EUR, etc.)
        stripe_price_id: Stripe price ID
        features: List of plan features
    """
    
    tier = StringField(required=True, unique=True, max_length=20)
    name = StringField(required=True, max_length=80)
    description = StringField()
    price = FloatField(required=True)
    currency = StringField(default="USD", max_length=3)
    stripe_price_id = StringField(unique=True, sparse=True)
    features = DictField(default={})
    
    meta = {
        'collection': 'subscription_plans',
        'indexes': ['tier']
    }
