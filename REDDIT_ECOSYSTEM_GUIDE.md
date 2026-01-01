# Reddit-Like Ecosystem API Documentation

## Overview

The Authors Hub now includes a comprehensive Reddit-like ecosystem with communities (subreddits), Q&A functionality, reviews, and advertising capabilities.

## Core Features

### 1. **Subreddits (Communities)**
- Create and manage topic-specific communities
- Join/leave communities
- Community rules and moderation

### 2. **Posts & Discussions**
- Create posts with support for text, links, images, and videos
- Upvote/downvote system
- Nested comments and replies
- Pin and lock posts

### 3. **Questions & Answers**
- Post questions within subreddits
- Community-based Q&A system
- Answer voting system

### 4. **Reviews**
- Publish book reviews within communities
- Community review discovery
- Rating system (1-5 stars)

### 5. **Advertisements**
- Create targeted ad campaigns
- Track impressions and clicks
- Schedule ads for specific date ranges
- Multi-subreddit targeting

---

## API Endpoints

### Subreddit Endpoints

#### Create Subreddit
```
POST /api/v1/reddit/subreddits
Authorization: Bearer <token>

Request Body:
{
  "name": "BookRecommendations",
  "display_name": "Book Recommendations",
  "description": "Share and discover great books",
  "category": "books",  // books, writing, publishing, authors, general
  "is_private": false
}

Response (201):
{
  "id": "507...",
  "name": "BookRecommendations",
  "display_name": "Book Recommendations",
  "description": "Share and discover great books",
  "owner_id": "user_123",
  "member_count": 1,
  "post_count": 0,
  "category": "books",
  "is_private": false,
  "created_at": "2026-01-01T10:00:00Z"
}
```

#### List Subreddits
```
GET /api/v1/reddit/subreddits?category=books&sort=members&page=1&limit=20

Response (200):
{
  "subreddits": [
    {
      "id": "507...",
      "name": "BookRecommendations",
      "display_name": "Book Recommendations",
      "description": "Share and discover great books",
      "member_count": 48200,
      "post_count": 1200,
      "category": "books",
      "created_at": "2025-06-15T10:00:00Z"
    },
    ...
  ],
  "total": 150,
  "page": 1,
  "pages": 8
}
```

#### Get Subreddit Details
```
GET /api/v1/reddit/subreddits/<subreddit_id>

Response (200):
{
  "id": "507...",
  "name": "BookRecommendations",
  "display_name": "Book Recommendations",
  "description": "Share and discover great books",
  "icon_url": "https://...",
  "banner_url": "https://...",
  "owner_id": "user_123",
  "moderators": ["user_456", "user_789"],
  "member_count": 48200,
  "post_count": 1200,
  "rules": [
    "Be respectful and civil",
    "No spam",
    "Use spoiler tags"
  ],
  "is_private": false,
  "category": "books",
  "created_at": "2025-06-15T10:00:00Z"
}
```

#### Join Subreddit
```
POST /api/v1/reddit/subreddits/<subreddit_id>/join
Authorization: Bearer <token>

Response (200):
{
  "message": "Successfully joined subreddit"
}
```

#### Leave Subreddit
```
POST /api/v1/reddit/subreddits/<subreddit_id>/leave
Authorization: Bearer <token>

Response (200):
{
  "message": "Successfully left subreddit"
}
```

---

### Post Endpoints

#### Create Post
```
POST /api/v1/reddit/posts
Authorization: Bearer <token>

Request Body:
{
  "subreddit_id": "507...",
  "title": "What book changed your perspective?",
  "content": "I just finished 'Educated' and...",
  "post_type": "text",  // text, link, image, video
  "url": "https://...",
  "image_url": "https://...",
  "tags": ["education", "memoir"]
}

Response (201):
{
  "id": "507...",
  "user_id": "user_123",
  "subreddit_id": "507...",
  "title": "What book changed your perspective?",
  "content": "I just finished 'Educated' and...",
  "post_type": "text",
  "upvotes": 0,
  "downvotes": 0,
  "comments_count": 0,
  "is_pinned": false,
  "is_locked": false,
  "created_at": "2026-01-01T10:00:00Z"
}
```

#### List Posts
```
GET /api/v1/reddit/posts?subreddit_id=507...&sort=new&page=1&limit=20

Query Parameters:
- subreddit_id (optional): Filter by subreddit
- sort: new, hot, top (default: new)
- page: Page number (default: 1)
- limit: Items per page (default: 20)

Response (200):
{
  "posts": [
    {
      "id": "507...",
      "user_id": "user_123",
      "subreddit_id": "507...",
      "title": "What book changed your perspective?",
      "content": "I just finished...",
      "post_type": "text",
      "upvotes": 1200,
      "downvotes": 45,
      "comments_count": 342,
      "created_at": "2026-01-01T10:00:00Z"
    },
    ...
  ],
  "total": 1200,
  "page": 1,
  "pages": 60
}
```

#### Get Post Details
```
GET /api/v1/reddit/posts/<post_id>

Response (200):
{
  "id": "507...",
  "user_id": "user_123",
  "subreddit_id": "507...",
  "title": "What book changed your perspective?",
  "content": "I just finished 'Educated'...",
  "post_type": "text",
  "upvotes": 1200,
  "downvotes": 45,
  "comments_count": 342,
  "is_pinned": false,
  "is_locked": false,
  "created_at": "2026-01-01T10:00:00Z",
  "comments": [
    {
      "id": "507...",
      "user_id": "user_456",
      "content": "This book completely changed...",
      "upvotes": 456,
      "downvotes": 12,
      "created_at": "2026-01-01T11:00:00Z"
    },
    ...
  ]
}
```

#### Upvote Post
```
POST /api/v1/reddit/posts/<post_id>/upvote
Authorization: Bearer <token>

Response (200):
{
  "message": "Post upvoted"
}
```

#### Downvote Post
```
POST /api/v1/reddit/posts/<post_id>/downvote
Authorization: Bearer <token>

Response (200):
{
  "message": "Post downvoted"
}
```

---

### Comment Endpoints

#### Add Comment
```
POST /api/v1/reddit/posts/<post_id>/comments
Authorization: Bearer <token>

Request Body:
{
  "content": "This book really inspired me...",
  "parent_comment_id": "507..."  // optional, for nested replies
}

Response (201):
{
  "id": "507...",
  "user_id": "user_123",
  "post_id": "507...",
  "parent_comment_id": null,
  "content": "This book really inspired me...",
  "upvotes": 0,
  "downvotes": 0,
  "created_at": "2026-01-01T10:00:00Z"
}
```

#### Upvote Comment
```
POST /api/v1/reddit/comments/<comment_id>/upvote
Authorization: Bearer <token>

Response (200):
{
  "message": "Comment upvoted"
}
```

---

### Advertisement Endpoints

#### Create Advertisement
```
POST /api/v1/reddit/ads
Authorization: Bearer <token>

Request Body:
{
  "title": "My New Thriller Novel",
  "content": "Discover the suspense in 'Dark Shadows'",
  "image_url": "https://...",
  "target_url": "https://amazon.com/...",
  "target_subreddits": ["507f...", "507g..."],
  "start_date": "2026-01-01",
  "end_date": "2026-01-31",
  "category": "book",
  "budget": 99.99
}

Response (201):
{
  "id": "507...",
  "user_id": "user_123",
  "title": "My New Thriller Novel",
  "content": "Discover the suspense in 'Dark Shadows'",
  "image_url": "https://...",
  "target_url": "https://amazon.com/...",
  "impressions": 0,
  "clicks": 0,
  "is_active": true,
  "category": "book",
  "budget": 99.99,
  "start_date": "2026-01-01",
  "end_date": "2026-01-31",
  "created_at": "2026-01-01T10:00:00Z"
}
```

#### Get Active Advertisements
```
GET /api/v1/reddit/ads?subreddit_id=507...&limit=3

Response (200):
{
  "ads": [
    {
      "id": "507...",
      "title": "My New Thriller Novel",
      "content": "Discover the suspense...",
      "image_url": "https://...",
      "target_url": "https://...",
      "impressions": 1234,
      "clicks": 56,
      "is_active": true,
      "category": "book",
      "created_at": "2026-01-01T10:00:00Z"
    },
    ...
  ],
  "count": 3
}
```

#### Record Ad Impression
```
POST /api/v1/reddit/ads/<ad_id>/impression

Response (200):
{
  "message": "Impression recorded"
}
```

#### Record Ad Click
```
POST /api/v1/reddit/ads/<ad_id>/click

Response (200):
{
  "message": "Click recorded"
}
```

---

### Questions in Subreddits

#### Post Question to Subreddit
```
POST /api/v1/reddit/subreddits/<subreddit_id>/questions
Authorization: Bearer <token>

Request Body:
{
  "title": "How do I improve my writing?",
  "content": "I've been writing for a year and...",
  "tags": ["writing-craft", "tips"]
}

Response (201):
{
  "question": {...},
  "post": {...}
}
```

#### Get Subreddit Reviews
```
GET /api/v1/reddit/subreddits/<subreddit_id>/reviews?page=1&limit=10

Response (200):
{
  "reviews": [
    {
      "id": "507...",
      "user_id": "user_123",
      "book_id": "507...",
      "rating": 5,
      "title": "Life-changing read",
      "content": "This book completely transformed...",
      "likes_count": 234,
      "created_at": "2026-01-01T10:00:00Z"
    },
    ...
  ],
  "total": 45,
  "page": 1,
  "pages": 5
}
```

---

## Error Responses

All endpoints return appropriate HTTP status codes and error messages:

```
400 Bad Request
{
  "error": "Description of validation or input error"
}

401 Unauthorized
{
  "error": "Authentication required"
}

403 Forbidden
{
  "error": "Permission denied"
}

404 Not Found
{
  "error": "Resource not found"
}

409 Conflict
{
  "error": "Resource already exists or conflict"
}

500 Internal Server Error
{
  "error": "Internal server error"
}
```

---

## Authentication

All endpoints requiring authorization use JWT Bearer tokens:

```
Authorization: Bearer <jwt_token>
```

Obtain a token by logging in via the Auth endpoints.

---

## Rate Limits

- 100 requests per minute per user
- 1000 requests per hour per user

---

## Data Models

### Subreddit
- `id`: Unique identifier
- `name`: Unique subreddit name
- `display_name`: Display name
- `description`: Community description
- `owner_id`: Owner user ID
- `moderators`: List of moderator IDs
- `member_count`: Total members
- `post_count`: Total posts
- `rules`: Community rules
- `is_private`: Private subreddit flag
- `category`: Category (books, writing, publishing, authors, general)
- `created_at`: Creation timestamp

### RedditPost
- `id`: Unique identifier
- `user_id`: Author user ID
- `subreddit_id`: Parent subreddit ID
- `title`: Post title
- `content`: Post content (optional)
- `post_type`: text, link, image, video
- `url`: URL for link posts
- `image_url`: Image URL for image posts
- `tags`: List of tags
- `upvotes`: Upvote count
- `downvotes`: Downvote count
- `comments_count`: Total comments
- `is_pinned`: Pinned flag
- `is_locked`: Locked flag
- `created_at`: Creation timestamp

### RedditComment
- `id`: Unique identifier
- `user_id`: Author user ID
- `post_id`: Parent post ID
- `parent_comment_id`: Parent comment ID (for nested replies)
- `content`: Comment text
- `upvotes`: Upvote count
- `downvotes`: Downvote count
- `created_at`: Creation timestamp

### Advertisement
- `id`: Unique identifier
- `user_id`: Advertiser user ID
- `title`: Ad title
- `content`: Ad description
- `image_url`: Ad image
- `target_url`: Click destination
- `target_subreddits`: List of subreddit IDs
- `start_date`: Campaign start date
- `end_date`: Campaign end date
- `budget`: Budget amount
- `impressions`: Impression count
- `clicks`: Click count
- `is_active`: Active flag
- `category`: Ad category
- `created_at`: Creation timestamp

---

## Examples

### Create a Community and Post
```bash
# 1. Create a subreddit
curl -X POST http://localhost:5000/api/v1/reddit/subreddits \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "MyBookClub",
    "display_name": "My Book Club",
    "description": "Discussion of this month'"'"'s reading",
    "category": "books"
  }'

# Response: {"id": "507...", "name": "MyBookClub", ...}

# 2. Create a post
curl -X POST http://localhost:5000/api/v1/reddit/posts \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{
    "subreddit_id": "507...",
    "title": "Thoughts on this month'"'"'s book?",
    "content": "What did everyone think about...",
    "tags": ["book-club", "discussion"]
  }'
```

### Create an Advertisement
```bash
curl -X POST http://localhost:5000/api/v1/reddit/ads \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "New Mystery Novel",
    "content": "Solve the puzzle in my new thriller",
    "image_url": "https://...",
    "target_url": "https://amazon.com/...",
    "target_subreddits": ["507a...", "507b..."],
    "start_date": "2026-01-01",
    "end_date": "2026-01-31",
    "budget": 99.99
  }'
```

---

## Frontend Integration

The `/communities` route serves the Reddit ecosystem UI at:
```
http://localhost:5000/communities
```

The frontend communicates with the API endpoints to:
- List and browse communities
- Create and participate in posts
- Vote on posts and comments
- Create and manage advertisements
- View community-specific questions and reviews
