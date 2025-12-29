# eBook Subscription Platform

A modern, feature-rich Python-based eBook subscription platform with JWT authentication, Stripe payment integration, and comprehensive reading features.

## Features

- **User Management**: Registration, login, profile management
- **eBook Library**: Browse, search, and filter books by genre/author
- **Reading Interface**: Track reading progress with bookmarks
- **Subscription System**: Multiple tiers (Free, Premium, Enterprise) with Stripe integration
- **Social Features**: Reviews, ratings, and reading lists
- **Admin Dashboard**: Content and user management
- **Security**: Bcrypt password hashing, JWT authentication, SQL injection prevention

## Technology Stack

### Backend
- **Framework**: Flask 3.0
- **Database**: PostgreSQL with SQLAlchemy ORM
- **Authentication**: Flask-JWT-Extended with JWT tokens
- **Payment**: Stripe API integration
- **Cache**: Redis for session and data caching
- **Task Queue**: Celery for async operations
- **Search**: Elasticsearch for full-text search

### Frontend
- **Templates**: Jinja2
- **Styling**: TailwindCSS
- **JavaScript**: Alpine.js / Vanilla JS
- **eBook Reader**: PDF.js, epub.js

## Project Structure

```
project/
├── app/
│   ├── models/              # SQLAlchemy models
│   │   ├── __init__.py      # Base model and db initialization
│   │   ├── user.py          # User model
│   │   ├── book.py          # Book and Author models
│   │   ├── subscription.py  # Subscription and Plan models
│   │   ├── reading.py       # ReadingProgress, Bookmark, Review models
│   │   └── payment.py       # Payment and Notification models
│   │
│   ├── controllers/         # Route handlers and endpoints
│   │   ├── auth_controller.py      # Authentication endpoints
│   │   ├── book_controller.py      # Book and library endpoints
│   │   └── reading_controller.py   # Reading progress endpoints
│   │
│   ├── services/            # Business logic and external integrations
│   │   ├── auth_service.py         # Authentication logic
│   │   ├── subscription_service.py # Subscription and payment logic
│   │   ├── book_service.py         # Book search and management
│   │   └── reading_service.py      # Reading tracking logic
│   │
│   ├── middleware/          # Request/response processing
│   │   ├── auth.py         # Authentication decorators
│   │   └── errors.py       # Error handling
│   │
│   ├── utils/              # Helper utilities
│   │   ├── exceptions.py   # Custom exceptions
│   │   ├── validators.py   # Input validation
│   │   ├── helpers.py      # Utility functions
│   │   └── logger.py       # Logging configuration
│   │
│   ├── views/              # UI and static files
│   │   ├── templates/      # Jinja2 HTML templates
│   │   └── static/         # CSS, JavaScript, images
│   │
│   └── __init__.py         # Flask app factory
│
├── config/                 # Configuration management
│   ├── config.py          # Environment configurations
│   └── __init__.py
│
├── migrations/            # Database migrations (Alembic)
├── tests/                 # Test suite
│   ├── conftest.py       # Test fixtures
│   ├── test_auth.py      # Authentication tests
│   ├── test_books.py     # Book endpoint tests
│   └── test_reading.py   # Reading feature tests
│
├── run.py                 # Application entry point
├── requirements.txt       # Python dependencies
├── .env.example          # Environment variables template
├── .gitignore            # Git ignore rules
└── README.md             # This file
```

## Installation

### Prerequisites

- Python 3.10+
- PostgreSQL 12+
- Redis 6.0+
- pip (Python package manager)

### Setup

1. **Clone the repository**
```bash
git clone <repository-url>
cd authors-and-readers-hub-py-app
```

2. **Create virtual environment**
```bash
python -m venv venv
# On Windows
venv\Scripts\activate
# On macOS/Linux
source venv/bin/activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Configure environment**
```bash
cp .env.example .env
# Edit .env with your configuration
```

5. **Create database**
```bash
createdb ebook_hub
# Or use your PostgreSQL GUI
```

6. **Initialize database**
```bash
flask db upgrade
# Or manually run migrations
```

7. **Run application**
```bash
python run.py
```

The application will be available at `http://localhost:5000`

## API Documentation

### Authentication Endpoints

#### Register User
```
POST /api/auth/register
Content-Type: application/json

{
    "username": "john_doe",
    "email": "john@example.com",
    "password": "SecurePass123!",
    "first_name": "John",
    "last_name": "Doe"
}
```

#### Login
```
POST /api/auth/login
Content-Type: application/json

{
    "username": "john_doe",
    "password": "SecurePass123!"
}
```

#### Refresh Token
```
POST /api/auth/refresh
Authorization: Bearer <refresh_token>
```

#### Change Password
```
POST /api/auth/change-password
Authorization: Bearer <access_token>
Content-Type: application/json

{
    "old_password": "OldPass123!",
    "new_password": "NewPass456!"
}
```

### Book Endpoints

#### List Books
```
GET /api/books/?page=1&per_page=20
```

#### Get Book Details
```
GET /api/books/<book_id>
```

#### Search Books
```
GET /api/books/search?q=query&page=1&per_page=20
```

#### Get Books by Genre
```
GET /api/books/genre/<genre>
```

#### Get Popular Books
```
GET /api/books/popular?limit=10
```

#### Get Author Details
```
GET /api/books/authors/<author_id>
```

#### Get Book Reviews
```
GET /api/books/<book_id>/reviews?page=1
```

#### Create Review
```
POST /api/books/<book_id>/reviews
Authorization: Bearer <access_token>
Content-Type: application/json

{
    "rating": 4,
    "title": "Great book!",
    "content": "I really enjoyed reading this..."
}
```

### Reading Progress Endpoints

#### Get Reading Progress
```
GET /api/reading/progress/<book_id>
Authorization: Bearer <access_token>
```

#### Update Reading Progress
```
POST /api/reading/progress/<book_id>
Authorization: Bearer <access_token>
Content-Type: application/json

{
    "page": 150
}
```

#### Get Bookmarks
```
GET /api/reading/bookmarks/<book_id>
Authorization: Bearer <access_token>
```

#### Add Bookmark
```
POST /api/reading/bookmarks/<book_id>
Authorization: Bearer <access_token>
Content-Type: application/json

{
    "page": 125,
    "note": "Important passage about..."
}
```

#### Get Reading History
```
GET /api/reading/history?page=1&per_page=20
Authorization: Bearer <access_token>
```

#### Get Reading Lists
```
GET /api/reading/lists
Authorization: Bearer <access_token>
```

#### Create Reading List
```
POST /api/reading/lists
Authorization: Bearer <access_token>
Content-Type: application/json

{
    "name": "Sci-Fi Favorites",
    "description": "My favorite science fiction books",
    "is_public": false
}
```

## Configuration

### Environment Variables

See `.env.example` for all available configuration options.

Key variables:
- `FLASK_ENV`: Environment (development, testing, production)
- `DATABASE_URL`: PostgreSQL connection string
- `JWT_SECRET_KEY`: JWT signing key
- `STRIPE_SECRET_KEY`: Stripe API key
- `REDIS_URL`: Redis connection string

## Testing

Run tests with pytest:

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=app

# Run specific test file
pytest tests/test_auth.py

# Run verbose
pytest -v
```

## Code Quality

### Format Code
```bash
black app/ config/ tests/
```

### Check Linting
```bash
flake8 app/ config/ tests/
isort app/ config/ tests/
```

### Security Audit
```bash
bandit -r app/
```

## Database Migrations

Using Alembic for database migrations:

```bash
# Create new migration
flask db migrate -m "Description"

# Apply migrations
flask db upgrade

# Rollback
flask db downgrade
```

## Error Handling

The application uses custom exceptions for consistent error handling:

- `ValidationError` (400): Invalid input data
- `AuthenticationError` (401): Authentication failed
- `AuthorizationError` (403): Insufficient permissions
- `NotFoundError` (404): Resource not found
- `ConflictError` (409): Resource conflict
- `RateLimitError` (429): Rate limit exceeded
- `PaymentError` (402): Payment processing failed

## Security Features

- ✅ Password hashing with bcrypt
- ✅ JWT authentication
- ✅ SQL injection prevention via ORM
- ✅ CSRF protection
- ✅ XSS prevention
- ✅ HTTPS enforcement (production)
- ✅ Rate limiting
- ✅ Secure session management
- ✅ Input validation and sanitization

## Performance

- Database query optimization with indexes
- Redis caching for frequently accessed data
- Pagination for large result sets
- Connection pooling
- Lazy loading for eBook content
- Async task processing with Celery

## Contributing

1. Create a feature branch
2. Commit changes
3. Push to branch
4. Create Pull Request

## License

This project is licensed under the MIT License - see LICENSE file for details.

## Support

For support, please create an issue in the repository or contact the development team.

## Roadmap

- [ ] Admin dashboard UI
- [ ] Advanced recommendation engine
- [ ] Offline reading capability
- [ ] Social reading features
- [ ] Mobile app
- [ ] Multi-language support
- [ ] Analytics dashboard
- [ ] Advanced search filters
