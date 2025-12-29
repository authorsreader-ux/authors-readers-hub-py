"""Subscription and payment service."""

import stripe
from app.models.subscription import Subscription, SubscriptionPlan, SubscriptionTier
from app.models.payment import Payment
from app.models.user import User
from app.utils.exceptions import PaymentError, NotFoundError, ValidationError
from app.utils.logger import get_logger
from config.config import get_config
from datetime import datetime, timedelta

logger = get_logger(__name__)
config = get_config()

# Initialize Stripe
stripe.api_key = config.STRIPE_SECRET_KEY


class SubscriptionService:
    """Service for subscription operations."""
    
    @staticmethod
    def get_or_create_subscription_plan(tier: str) -> SubscriptionPlan:
        """Get or create subscription plan.
        
        Args:
            tier: Subscription tier
            
        Returns:
            Subscription plan instance
        """
        plan = SubscriptionPlan.objects(tier=tier).first()
        
        if plan:
            return plan
        
        # Create default plans
        plans_data = {
            SubscriptionTier.FREE.value: {
                "name": "Free",
                "price": 0.0,
                "features": {
                    "max_books": 5,
                    "offline_reading": False,
                    "ad_free": False,
                }
            },
            SubscriptionTier.PREMIUM.value: {
                "name": "Premium",
                "price": 9.99,
                "features": {
                    "max_books": 50,
                    "offline_reading": True,
                    "ad_free": True,
                }
            },
            SubscriptionTier.ENTERPRISE.value: {
                "name": "Enterprise",
                "price": 29.99,
                "features": {
                    "max_books": None,  # Unlimited
                    "offline_reading": True,
                    "ad_free": True,
                    "advanced_analytics": True,
                }
            },
        }
        
        plan_data = plans_data.get(tier)
        if not plan_data:
            raise ValidationError(f"Unknown subscription tier: {tier}")
        
        plan = SubscriptionPlan(
            tier=tier,
            name=plan_data["name"],
            price=plan_data["price"],
            features=plan_data["features"],
        )
        plan.save()
        return plan
    
    @staticmethod
    def upgrade_subscription(user: User, new_tier: str) -> Subscription:
        """Upgrade user subscription.
        
        Args:
            user: User instance
            new_tier: New subscription tier
            
        Returns:
            Updated subscription
            
        Raises:
            ValidationError: If upgrade is invalid
        """
        subscription = Subscription.objects(user_id=str(user.id)).first()
        if not subscription:
            raise NotFoundError("Subscription")
        
        current_tier = subscription.tier
        if current_tier == new_tier:
            raise ValidationError("Already subscribed to this tier")
        
        # Check tier hierarchy for upgrades
        tier_hierarchy = [
            SubscriptionTier.FREE.value,
            SubscriptionTier.PREMIUM.value,
            SubscriptionTier.ENTERPRISE.value,
        ]
        
        current_index = tier_hierarchy.index(current_tier) if current_tier in tier_hierarchy else 0
        new_index = tier_hierarchy.index(new_tier) if new_tier in tier_hierarchy else 0
        
        if new_index < current_index:
            raise ValidationError("Cannot downgrade subscription directly. Please contact support.")
        
        subscription.upgrade_tier(new_tier)
        subscription.save()
        
        logger.info(f"User {user.username} upgraded to {new_tier}")
        return subscription
    
    @staticmethod
    def create_stripe_subscription(user: User, price_id: str) -> Payment:
        """Create Stripe subscription for user.
        
        Args:
            user: User instance
            price_id: Stripe price ID
            
        Returns:
            Payment record
            
        Raises:
            PaymentError: If payment fails
        """
        try:
            subscription = Subscription.objects(user_id=str(user.id)).first()
            if not subscription:
                raise NotFoundError("Subscription")
            
            # Create Stripe customer
            customer = stripe.Customer.create(
                email=user.email,
                metadata={"user_id": str(user.id), "username": user.username}
            )
            
            # Create subscription
            stripe_sub = stripe.Subscription.create(
                customer=customer.id,
                items=[{"price": price_id}],
                payment_behavior="default_incomplete",
                expand=["latest_invoice.payment_intent"],
            )
            
            # Create payment record
            payment = Payment(
                subscription_id=str(subscription.id),
                amount=0.0,  # Will be updated when payment processes
                stripe_payment_id=stripe_sub.id,
                status="pending",
            )
            payment.save()
            
            logger.info(f"Stripe subscription created for user {user.username}")
            return payment
        
        except stripe.error.CardError as e:
            logger.error(f"Card error for user {user.username}: {str(e)}")
            raise PaymentError("Your card was declined. Please try another payment method.")
        
        except stripe.error.StripeError as e:
            logger.error(f"Stripe error for user {user.username}: {str(e)}")
            raise PaymentError(f"Payment processing error: {str(e)}")
    
    @staticmethod
    def cancel_subscription(user: User) -> None:
        """Cancel user subscription.
        
        Args:
            user: User instance
        """
        subscription = Subscription.objects(user_id=str(user.id)).first()
        if not subscription:
            raise NotFoundError("Subscription")
        
        # Cancel Stripe subscription if exists
        if subscription.stripe_subscription_id:
            try:
                stripe.Subscription.delete(subscription.stripe_subscription_id)
            except stripe.error.StripeError as e:
                logger.error(f"Error canceling Stripe subscription: {str(e)}")
        
        # Cancel local subscription
        subscription.cancel()
        subscription.save()
        
        logger.info(f"Subscription cancelled for user {user.username}")
