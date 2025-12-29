"""
Database seeding script - Populates MongoDB with sample data for testing
Run with: python seed_database.py
"""

import os
import sys
from datetime import datetime, timedelta

# Add app to path
sys.path.insert(0, os.path.dirname(__file__))

from app import create_app
from mongoengine import connect
from app.models import (
    User, Book, ReadingProgress, Subscription, Payment,
    UserProfile, UserFollow, UserBlock,
    Review, ReviewLike, ReviewComment,
    Post, PostLike, PostComment,
    BookClub, BookClubMember, BookClubBook, BookClubDiscussion,
    ReadingChallenge, ChallengeParticipant,
    ActivityFeed, Notification,
    Report
)
from app.models.book import Author

# Sample data
SAMPLE_USERS = [
    {
        'username': 'sarah_reader',
        'email': 'sarah@example.com',
        'password': 'password123',
        'first_name': 'Sarah',
        'last_name': 'Johnson',
        'is_active': True
    },
    {
        'username': 'james_bookworm',
        'email': 'james@example.com',
        'password': 'password123',
        'first_name': 'James',
        'last_name': 'Smith',
        'is_active': True
    },
    {
        'username': 'emily_novelist',
        'email': 'emily@example.com',
        'password': 'password123',
        'first_name': 'Emily',
        'last_name': 'Williams',
        'is_active': True
    },
    {
        'username': 'mike_thriller',
        'email': 'mike@example.com',
        'password': 'password123',
        'first_name': 'Michael',
        'last_name': 'Brown',
        'is_active': True
    },
    {
        'username': 'alex_fantasy',
        'email': 'alex@example.com',
        'password': 'password123',
        'first_name': 'Alexandra',
        'last_name': 'Davis',
        'is_active': True
    },
    {
        'username': 'david_classics',
        'email': 'david@example.com',
        'password': 'password123',
        'first_name': 'David',
        'last_name': 'Miller',
        'is_active': True
    }
]

SAMPLE_BOOKS = [
    {
        'author_name': 'Matt Haig',
        'title': 'The Midnight Library',
        'isbn': '9780525559474',
        'description': 'A dazzling novel about all the choices that go into a life well lived.',
        'genre': 'Fantasy',
        'pages': 304,
        'rating': 4.5,
        'cover_image_url': 'https://via.placeholder.com/300x450?text=Midnight+Library',
        'publication_date': datetime(2020, 8, 13).date(),
        'file_path': '/books/midnight_library.pdf',
        'file_format': 'pdf'
    },
    {
        'author_name': 'James Clear',
        'title': 'Atomic Habits',
        'isbn': '9780735211292',
        'description': 'Tiny changes, remarkable results.',
        'genre': 'Self-Help',
        'pages': 320,
        'rating': 4.7,
        'cover_image_url': 'https://via.placeholder.com/300x450?text=Atomic+Habits',
        'publication_date': datetime(2018, 10, 16).date(),
        'file_path': '/books/atomic_habits.pdf',
        'file_format': 'pdf'
    },
    {
        'author_name': 'Taylor Jenkins Reid',
        'title': 'The Seven Husbands of Evelyn Hugo',
        'isbn': '9781492235546',
        'description': 'Old Hollywood glamour, secrets, and a woman with a scandalous past.',
        'genre': 'Fiction',
        'pages': 400,
        'rating': 4.6,
        'cover_image_url': 'https://via.placeholder.com/300x450?text=Seven+Husbands',
        'publication_date': datetime(2017, 6, 13).date(),
        'file_path': '/books/seven_husbands.pdf',
        'file_format': 'pdf'
    },
    {
        'author_name': 'Andy Weir',
        'title': 'Project Hail Mary',
        'isbn': '9780593135204',
        'description': 'A lone astronaut must save Earth from extinction.',
        'genre': 'Science Fiction',
        'pages': 512,
        'rating': 4.8,
        'cover_image_url': 'https://via.placeholder.com/300x450?text=Project+Hail+Mary',
        'publication_date': datetime(2021, 5, 4).date(),
        'file_path': '/books/hail_mary.pdf',
        'file_format': 'pdf'
    },
    {
        'author_name': 'Frank Herbert',
        'title': 'Dune',
        'isbn': '9780441172719',
        'description': 'An epic tale of politics, religion, and ecology on a desert planet.',
        'genre': 'Science Fiction',
        'pages': 688,
        'rating': 4.7,
        'cover_image_url': 'https://via.placeholder.com/300x450?text=Dune',
        'publication_date': datetime(1965, 6, 1).date(),
        'file_path': '/books/dune.pdf',
        'file_format': 'pdf'
    },
    {
        'author_name': 'H.G. Wells',
        'title': 'The Invisible Man',
        'isbn': '9780451530786',
        'description': 'A scientist discovers the secret to invisibility with tragic consequences.',
        'genre': 'Science Fiction',
        'pages': 193,
        'rating': 4.2,
        'cover_image_url': 'https://via.placeholder.com/300x450?text=Invisible+Man',
        'publication_date': datetime(1897, 7, 29).date(),
        'file_path': '/books/invisible_man.pdf',
        'file_format': 'pdf'
    }
]

def clear_collections():
    """Clear existing data"""
    print("Clearing existing collections...")
    models_to_clear = [
        Author,
        UserProfile, UserFollow, UserBlock,
        Review, ReviewLike, ReviewComment,
        Post, PostLike, PostComment,
        BookClub, BookClubMember, BookClubBook, BookClubDiscussion,
        ReadingChallenge, ChallengeParticipant,
        ActivityFeed, Notification,
        Report, User, Book, ReadingProgress, Subscription, Payment
    ]
    
    for model in models_to_clear:
        try:
            model.drop_collection()
            print(f"  [OK] Cleared {model.__name__}")
        except Exception as e:
            print(f"  [ERR] Error clearing {model.__name__}: {e}")

def seed_users():
    """Create sample users"""
    print("\nCreating sample users...")
    users = []
    for user_data in SAMPLE_USERS:
        password = user_data.pop('password')
        user = User(**user_data)
        user.set_password(password)
        user.save()
        users.append(user)
        print(f"  [OK] Created user: {user.username}")
    return users

def seed_books():
    """Create sample books"""
    print("\nCreating sample books...")
    books = []
    for book_data in SAMPLE_BOOKS:
        author_name = book_data.pop('author_name')
        
        author = Author.objects(name=author_name).first()
        if not author:
            author = Author(name=author_name, biography=f"Author of great works")
            author.save()
        
        book = Book(author_id=str(author.id), **book_data)
        book.save()
        books.append(book)
        print(f"  [OK] Created book: {book.title}")
    return books

def seed_user_profiles(users):
    """Create user profiles"""
    print("\nCreating user profiles...")
    profiles = []
    profile_data = [
        {
            'display_name': 'Sarah J.',
            'bio': 'Book lover, coffee enthusiast, always reading something new',
            'location': 'New York, USA',
            'website': 'https://sarahreads.com',
            'is_public': True,
            'reading_preferences': {'favorite_genres': ['Fiction', 'Mystery'], 'favorite_authors': ['Agatha Christie', 'Jane Austen']},
            'social_links': {'twitter': '@sarah_reads', 'instagram': '@sarahbooks'}
        },
        {
            'display_name': 'James B.',
            'bio': 'Science fiction addict | Book reviewer | Always up for a good discussion',
            'location': 'San Francisco, USA',
            'website': 'https://jamesreviewsbooks.com',
            'is_public': True,
            'reading_preferences': {'favorite_genres': ['Science Fiction', 'Fantasy'], 'favorite_authors': ['Isaac Asimov', 'Philip K. Dick']},
            'social_links': {'twitter': '@james_books', 'goodreads': 'jamessmith'}
        },
        {
            'display_name': 'Emily W.',
            'bio': 'Author | Book club organizer | Literary fiction enthusiast',
            'location': 'London, UK',
            'website': 'https://emilywritesbooks.com',
            'is_public': True,
            'reading_preferences': {'favorite_genres': ['Literary Fiction', 'Historical Fiction'], 'favorite_authors': ['Kazuo Ishiguro', 'Margaret Atwood']},
            'social_links': {'twitter': '@emily_novelist', 'instagram': '@emilybooks'}
        },
        {
            'display_name': 'Mike T.',
            'bio': 'Thriller and mystery fanatic | Reading one book a week',
            'location': 'Boston, USA',
            'website': None,
            'is_public': True,
            'reading_preferences': {'favorite_genres': ['Thriller', 'Mystery'], 'favorite_authors': ['Stephen King', 'Gillian Flynn']},
            'social_links': {}
        },
        {
            'display_name': 'Alexandra D.',
            'bio': 'Fantasy world explorer | Dragon lover | Bookstagram creator',
            'location': 'Toronto, Canada',
            'website': None,
            'is_public': True,
            'reading_preferences': {'favorite_genres': ['Fantasy', 'Young Adult'], 'favorite_authors': ['J.K. Rowling', 'Patrick Rothfuss']},
            'social_links': {'instagram': '@alex_fantasy_books'}
        },
        {
            'display_name': 'David M.',
            'bio': 'Classics enthusiast | Philosophy student | Book collector',
            'location': 'Oxford, UK',
            'website': None,
            'is_public': True,
            'reading_preferences': {'favorite_genres': ['Classics', 'Philosophy'], 'favorite_authors': ['Dostoevsky', 'Oscar Wilde']},
            'social_links': {}
        }
    ]
    
    for i, user in enumerate(users):
        profile = UserProfile(user_id=user.id, **profile_data[i])
        profile.save()
        profiles.append(profile)
        print(f"  [OK] Created profile for {user.username}")
    return profiles

def seed_follow_relationships(users):
    """Create follow relationships"""
    print("\nCreating follow relationships...")
    follows = [
        (users[0], users[1]),
        (users[0], users[2]),
        (users[1], users[0]),
        (users[1], users[4]),
        (users[2], users[0]),
        (users[3], users[1]),
        (users[3], users[4]),
        (users[4], users[2]),
        (users[5], users[0]),
        (users[5], users[1]),
    ]
    
    for follower, following in follows:
        follow = UserFollow(follower_id=follower.id, following_id=following.id)
        follow.save()
        print(f"  [OK] {follower.username} follows {following.username}")
    
    for user in users:
        following_count = UserFollow.objects(follower_id=user.id).count()
        followers_count = UserFollow.objects(following_id=user.id).count()
        profile = UserProfile.objects(user_id=user.id).first()
        if profile:
            profile.total_following = following_count
            profile.total_followers = followers_count
            profile.save()

def seed_reviews(users, books):
    """Create sample reviews"""
    print("\nCreating sample reviews...")
    review_data = [
        {
            'user_id': users[0].id,
            'book_id': books[0].id,
            'rating': 5,
            'title': 'A Life-Changing Read',
            'content': 'This book moved me to tears. The concept of parallel lives is fascinating and deeply thought-provoking.',
            'spoiler_warning': False
        },
        {
            'user_id': users[1].id,
            'book_id': books[3].id,
            'rating': 5,
            'title': 'Science Fiction at Its Best',
            'content': 'An absolutely thrilling adventure. The problem-solving and humor throughout made this impossible to put down.',
            'spoiler_warning': False
        },
        {
            'user_id': users[2].id,
            'book_id': books[1].id,
            'rating': 4,
            'title': 'Practical and Insightful',
            'content': 'Clear advice on building better habits. Some concepts are not entirely new, but the presentation is excellent.',
            'spoiler_warning': False
        },
        {
            'user_id': users[3].id,
            'book_id': books[2].id,
            'rating': 5,
            'title': 'Absolutely Captivating',
            'content': 'A masterpiece of storytelling. The twist at the end was incredible!',
            'spoiler_warning': True
        },
        {
            'user_id': users[4].id,
            'book_id': books[4].id,
            'rating': 5,
            'title': 'Epic World-Building',
            'content': 'The intricate world of Arrakis is absolutely incredible. This is a must-read for any fantasy fan.',
            'spoiler_warning': False
        },
        {
            'user_id': users[5].id,
            'book_id': books[5].id,
            'rating': 4,
            'title': 'A Classic for Good Reason',
            'content': 'Wells was ahead of his time. Still relevant and thought-provoking after all these years.',
            'spoiler_warning': False
        }
    ]
    
    for data in review_data:
        review = Review(**data)
        review.save()
        book = Book.objects(id=data['book_id']).first()
        if book:
            book.rating = (book.rating + data['rating']) / 2
            book.save()
        profile = UserProfile.objects(user_id=data['user_id']).first()
        if profile:
            profile.total_reviews += 1
            profile.save()
        print(f"  [OK] Review added for {book.title}")

def seed_posts(users):
    """Create community posts"""
    print("\nCreating community posts...")
    posts_data = [
        {
            'user_id': users[0].id,
            'post_type': 'text',
            'title': 'Reading Challenge Announcement',
            'content': 'Who wants to join me in reading 12 books this year? One book per month! Let me know if you are interested',
            'visibility': 'public'
        },
        {
            'user_id': users[1].id,
            'post_type': 'text',
            'title': 'Best Sci-Fi Books of 2024',
            'content': 'I have read so many great sci-fi books this year. Let me share my top picks...',
            'visibility': 'public',
            'tags': ['science-fiction', '2024', 'recommendations']
        },
        {
            'user_id': users[2].id,
            'post_type': 'text',
            'title': 'Starting a New Book Club!',
            'content': 'I am starting a literary fiction book club. Our first book will be Pachinko. Join us!',
            'visibility': 'public',
            'tags': ['book-club', 'literary-fiction']
        },
        {
            'user_id': users[3].id,
            'post_type': 'text',
            'title': 'Just Finished The Girl with the Dragon Tattoo',
            'content': 'Wow, what a page-turner! The mystery kept me guessing until the very end.',
            'visibility': 'public'
        },
        {
            'user_id': users[4].id,
            'post_type': 'text',
            'title': 'Fantasy Recommendations Needed!',
            'content': 'I just finished the Mistborn series and I am looking for my next fantasy adventure. Any suggestions?',
            'visibility': 'public',
            'tags': ['fantasy', 'recommendations']
        }
    ]
    
    for data in posts_data:
        post = Post(**data)
        post.save()
        print(f"  [OK] Post created")

def seed_book_clubs(users):
    """Create book clubs"""
    print("\nCreating book clubs...")
    clubs_data = [
        {
            'creator_id': users[0].id,
            'name': 'Modern Fiction Club',
            'description': 'A club dedicated to exploring contemporary fiction and discussing modern literature.',
            'privacy': 'public',
            'tags': ['fiction', 'contemporary', 'discussion']
        },
        {
            'creator_id': users[1].id,
            'name': 'Sci-Fi Enthusiasts',
            'description': 'For all science fiction lovers. We read and discuss sci-fi books, movies, and more.',
            'privacy': 'public',
            'tags': ['science-fiction', 'space', 'futurism']
        },
        {
            'creator_id': users[2].id,
            'name': 'Literary Classics',
            'description': 'Exploring timeless classics and their impact on literature.',
            'privacy': 'public',
            'tags': ['classics', 'literature', 'historical']
        },
        {
            'creator_id': users[4].id,
            'name': 'Fantasy Realm',
            'description': 'Journey through magical worlds and epic fantasy tales.',
            'privacy': 'public',
            'tags': ['fantasy', 'adventure', 'magic']
        }
    ]
    
    clubs = []
    for data in clubs_data:
        club = BookClub(**data, member_count=1)
        club.save()
        clubs.append(club)
        
        member = BookClubMember(club_id=club.id, user_id=data['creator_id'], role='admin')
        member.save()
        
        print(f"  [OK] Book club created: {club.name}")
    
    return clubs

def seed_reading_challenges(users):
    """Create reading challenges"""
    print("\nCreating reading challenges...")
    today = datetime.utcnow().date()
    challenges_data = [
        {
            'title': '52 Books in 2025',
            'description': 'Read one book per week throughout the year.',
            'challenge_type': 'book_count',
            'target_value': 52,
            'start_date': today,
            'end_date': today.replace(year=today.year + 1),
            'is_official': True,
            'tags': ['books', 'yearly-challenge']
        },
        {
            'title': 'Mystery Month',
            'description': 'Read as many mystery books as you can this month.',
            'challenge_type': 'book_count',
            'target_value': 5,
            'start_date': today.replace(day=1),
            'end_date': today.replace(day=28),
            'is_official': True,
            'tags': ['mystery', 'monthly']
        },
        {
            'title': 'Fantasy Quest',
            'description': 'Read 10 epic fantasy books and share your favorites.',
            'challenge_type': 'book_count',
            'target_value': 10,
            'start_date': today,
            'end_date': today.replace(month=6),
            'is_official': False,
            'tags': ['fantasy']
        }
    ]
    
    for data in challenges_data:
        challenge = ReadingChallenge(**data, created_by=users[0].id)
        challenge.save()
        
        participant = ChallengeParticipant(challenge_id=challenge.id, user_id=users[0].id)
        participant.save()
        
        for user in users[1:3]:
            participant = ChallengeParticipant(challenge_id=challenge.id, user_id=user.id)
            participant.save()
            challenge.participant_count += 1
        
        challenge.save()
        print(f"  [OK] Challenge created: {challenge.title}")

def seed_activity_feed(users):
    """Create activity feed entries"""
    print("\nCreating activity feed entries...")
    review = Review.objects.first()
    post = Post.objects.first()
    club = BookClub.objects.first()
    
    activities_data = [
        {
            'user_id': users[0].id,
            'activity_type': 'reviewed_book',
            'target_type': 'Review',
            'target_id': str(review.id) if review else str(review.id),
            'is_public': True
        },
        {
            'user_id': users[1].id,
            'activity_type': 'followed_user',
            'target_type': 'User',
            'target_id': str(users[0].id),
            'is_public': True
        },
        {
            'user_id': users[2].id,
            'activity_type': 'created_post',
            'target_type': 'Post',
            'target_id': str(post.id) if post else str(post.id),
            'is_public': True
        },
        {
            'user_id': users[3].id,
            'activity_type': 'joined_club',
            'target_type': 'BookClub',
            'target_id': str(club.id) if club else str(club.id),
            'is_public': True
        }
    ]
    
    for data in activities_data:
        activity = ActivityFeed(**data)
        activity.save()
        print(f"  [OK] Activity created")

def seed_notifications(users):
    """Create sample notifications"""
    print("\nCreating notifications...")
    post = Post.objects.first()
    notif = Notification(
        user_id=users[1].id,
        actor_id=users[0].id,
        notification_type='post_like',
        target_type='Post',
        target_id=str(post.id),
        content='liked your post',
        action_url=f'/community/posts/{post.id}',
        is_read=False
    )
    notif.save()
    print(f"  [OK] Like notification created")
    
    notif = Notification(
        user_id=users[0].id,
        actor_id=users[2].id,
        notification_type='new_follower',
        content='started following you',
        action_url=f'/community/@{users[2].username}',
        is_read=False
    )
    notif.save()
    print(f"  [OK] Follow notification created")

def seed_blocks_and_reports(users):
    """Create sample blocks and reports"""
    print("\nCreating blocks and reports...")
    
    block = UserBlock(
        blocker_id=users[0].id,
        blocked_id=users[5].id,
        reason='Inappropriate comments'
    )
    block.save()
    print(f"  [OK] User block created")
    
    post = Post.objects.first()
    report = Report(
        reporter_id=users[0].id,
        reported_user_id=post.user_id,
        target_type='Post',
        target_id=str(post.id),
        reason='spam',
        description='This post appears to be spam content'
    )
    report.save()
    print(f"  [OK] Report created")

def seed_database():
    """Main seeding function"""
    app = create_app()
    
    with app.app_context():
        print("=" * 60)
        print("SEEDING MONGODB DATABASE")
        print("=" * 60)
        
        try:
            clear_collections()
            
            users = seed_users()
            books = seed_books()
            profiles = seed_user_profiles(users)
            seed_follow_relationships(users)
            seed_reviews(users, books)
            seed_posts(users)
            clubs = seed_book_clubs(users)
            seed_reading_challenges(users)
            seed_activity_feed(users)
            seed_notifications(users)
            seed_blocks_and_reports(users)
            
            print("\n" + "=" * 60)
            print("DATABASE SEEDING COMPLETED SUCCESSFULLY!")
            print("=" * 60)
            print("\nSummary:")
            print(f"  Users: {User.objects.count()}")
            print(f"  Books: {Book.objects.count()}")
            print(f"  User Profiles: {UserProfile.objects.count()}")
            print(f"  Follow Relationships: {UserFollow.objects.count()}")
            print(f"  Reviews: {Review.objects.count()}")
            print(f"  Posts: {Post.objects.count()}")
            print(f"  Book Clubs: {BookClub.objects.count()}")
            print(f"  Book Club Members: {BookClubMember.objects.count()}")
            print(f"  Reading Challenges: {ReadingChallenge.objects.count()}")
            print(f"  Challenge Participants: {ChallengeParticipant.objects.count()}")
            print(f"  Activity Entries: {ActivityFeed.objects.count()}")
            print(f"  Notifications: {Notification.objects.count()}")
            print(f"  Blocks: {UserBlock.objects.count()}")
            print(f"  Reports: {Report.objects.count()}")
            print("=" * 60)
            
        except Exception as e:
            print(f"\nERROR DURING SEEDING: {e}")
            import traceback
            traceback.print_exc()
            return False
    
    return True

if __name__ == '__main__':
    success = seed_database()
    sys.exit(0 if success else 1)
