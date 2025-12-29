"""Payment and notification models."""

from app.models import BaseDocument
from mongoengine import StringField, FloatField, BooleanField, DateTimeField, DictField
from datetime import datetime
from typing import Optional


class Payment(BaseDocument):
    """Payment transaction model.
    
    Attributes:
        subscription_id: Subscription ID reference
        amount: Payment amount
        currency: Currency code
        stripe_payment_id: Stripe payment ID
        status: Payment status (pending, succeeded, failed)
        payment_method: Payment method used
    """
    
    subscription_id = StringField(required=True)
    amount = FloatField(required=True)
    currency = StringField(default="USD", max_length=3)
    stripe_payment_id = StringField(unique=True, sparse=True)
    status = StringField(default="pending", max_length=20)
    payment_method = StringField(max_length=50)
    
    meta = {
        'collection': 'payments',
        'indexes': ['subscription_id', 'status', 'created_at']
    }


class Notification(BaseDocument):
    """Notification model for user alerts.
    
    Attributes:
        user_id: User ID reference
        type: Notification type
        title: Notification title
        message: Notification message
        data: Additional notification data
        is_read: Whether notification has been read
    """
    
    user_id = StringField(required=True)
    type = StringField(required=True, max_length=50)  # email_notification, book_recommendation, etc.
    title = StringField(max_length=255)
    message = StringField()
    data = DictField()
    is_read = BooleanField(default=False)
    
    meta = {
        'collection': 'notifications',
        'indexes': ['user_id', 'is_read', 'created_at']
    }
    
    def mark_as_read(self) -> None:
        """Mark notification as read."""
        self.is_read = True
        self.updated_at = datetime.utcnow()


class AuditLog(BaseDocument):
    """Audit log for tracking system changes.
    
    Attributes:
        user_id: User who made the change (optional)
        action: Action performed
        entity_type: Type of entity affected
        entity_id: ID of entity affected
        old_values: Previous values
        new_values: New values
    """
    
    user_id = StringField()
    action = StringField(required=True, max_length=50)
    entity_type = StringField(required=True, max_length=50)
    entity_id = StringField(required=True)
    old_values = DictField()
    new_values = DictField()
    
    meta = {
        'collection': 'audit_logs',
        'indexes': ['user_id', 'action', 'entity_type', 'created_at']
    }
