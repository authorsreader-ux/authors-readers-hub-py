from app import create_app
from app.models import User, UserProfile, Subscription
from flask_jwt_extended import create_access_token
from datetime import datetime, timedelta

app = create_app()

with app.app_context():
    # Author user
    author_email = 'author@example.com'
    author = User.objects(email=author_email).first()
    if not author:
        author = User(username='author_user', email=author_email)
        author.set_password('password')
        author.save()
    profile = UserProfile.objects(user_id=author.id).first()
    if not profile:
        profile = UserProfile(user_id=author.id, display_name='AuthorUser', community_role='author')
        profile.save()

    # Subscribed user
    sub_email = 'subscriber@example.com'
    subscriber = User.objects(email=sub_email).first()
    if not subscriber:
        subscriber = User(username='sub_user', email=sub_email)
        subscriber.set_password('password')
        subscriber.save()
    sub_sub = Subscription.objects(user_id=str(subscriber.id)).first()
    if not sub_sub:
        sub_sub = Subscription(user_id=str(subscriber.id))
        sub_sub.tier = 'premium'
        sub_sub.start_date = datetime.utcnow()
        sub_sub.end_date = datetime.utcnow() + timedelta(days=365)
        sub_sub.is_active = True
        sub_sub.save()

    # Free user
    free_email = 'free@example.com'
    free_user = User.objects(email=free_email).first()
    if not free_user:
        free_user = User(username='free_user', email=free_email)
        free_user.set_password('password')
        free_user.save()
    free_profile = UserProfile.objects(user_id=free_user.id).first()
    if not free_profile:
        free_profile = UserProfile(user_id=free_user.id, display_name='FreeUser', community_role='member')
        free_profile.save()

    # Print access tokens for quick testing
    print('AUTHOR:', author.username, 'id=', str(author.id))
    print('ACCESS_TOKEN:', create_access_token(identity=str(author.id)))
    print()
    print('SUBSCRIBER:', subscriber.username, 'id=', str(subscriber.id))
    print('ACCESS_TOKEN:', create_access_token(identity=str(subscriber.id)))
    print()
    print('FREE:', free_user.username, 'id=', str(free_user.id))
    print('ACCESS_TOKEN:', create_access_token(identity=str(free_user.id)))

    print('\nSeed data created. Use printed JWT tokens as Bearer token for API requests.')