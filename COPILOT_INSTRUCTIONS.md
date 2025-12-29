# Project: Modern eBook Subscription Platform (Python MVC Architecture)

## Core Requirements:
- Python-based web application using MVC (Model-View-Controller) pattern
- Flask/Django framework with clean separation of concerns
- Subscription-based business model with multiple tiers (Free, Premium, Enterprise)
- User authentication and authorization with JWT tokens
- Online eBook reader with progress tracking and bookmarks
- Responsive UI with modern design patterns

## Technical Stack:
- Backend: Python 3.10+, Flask/Django, SQLAlchemy ORM
- Database: PostgreSQL with proper indexing
- Authentication: Flask-Login/Django-Auth + JWT for API
- Payment: Stripe integration for subscriptions
- Frontend: Jinja2 templates, TailwindCSS, vanilla JavaScript/Alpine.js
- eBook formats: PDF, EPUB support with epub.js or PDF.js
- Cache: Redis for session management and frequently accessed data
- Task Queue: Celery for background jobs (email notifications, analytics)

## Key Features to Implement:
1. User Management: Registration, login, profile, subscription status
2. eBook Library: Browse, search (Elasticsearch), filter by genre/author/rating
3. Reader Interface: In-browser reading, page turning, zoom, night mode
4. Reading Progress: Auto-save position, sync across devices
5. Subscription System: Plan selection, upgrade/downgrade, payment processing
6. Admin Dashboard: Content management, user analytics, revenue tracking
7. Recommendations: Basic ML-based book suggestions
8. Social Features: Reviews, ratings, reading lists

## Code Structure:
project/
├── app/
│   ├── models/         # Database models (User, Book, Subscription, ReadingProgress)
│   ├── controllers/    # Business logic and request handlers
│   ├── views/          # Templates and presentation layer
│   ├── services/       # External service integrations (Stripe, email)
│   ├── utils/          # Helper functions and validators
│   └── middleware/     # Authentication, logging, error handling
├── migrations/         # Database migrations
├── tests/              # Unit and integration tests
└── config/             # Environment configurations

## Best Practices to Follow:
- Use type hints for all function signatures
- Implement repository pattern for database operations
- Follow RESTful API design for endpoints
- Add comprehensive error handling with custom exceptions
- Use environment variables for sensitive configuration
- Implement rate limiting for API endpoints
- Add logging with different levels (debug, info, error)
- Write docstrings for all classes and functions
- Implement CSRF protection and XSS prevention
- Use database transactions for payment operations
- Create database indexes for frequently queried fields

## Security Requirements:
- Password hashing with bcrypt
- SQL injection prevention through ORM
- Secure session management
- HTTPS enforcement
- Input validation and sanitization
- Role-based access control (RBAC)
- Regular security audits with Bandit

## Performance Optimizations:
- Lazy loading for eBook content
- Database query optimization with select_related/prefetch_related
- CDN for static assets and eBook files
- Pagination for large lists
- Caching strategy for book metadata and user preferences

Generate code following these specifications with emphasis on maintainability, scalability, and security.