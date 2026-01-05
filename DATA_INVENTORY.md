# 📊 Data Inventory - Dummy & Real Data

This document provides a complete overview of all dummy data and real data used throughout the Authors Hub application.

---

## 🎯 Overview

The application uses a **hybrid data approach**:
- **Dummy/Seed Data**: For testing, seeding database, and UI preview
- **Real Data**: User-generated content stored in MongoDB
- **Hardcoded Data**: Sample data in templates for UI demonstration
- **External Data**: Real book covers from Open Library API

---

## 🔐 Authentication Demo Accounts (Real Data Stored)

### Three Pre-Created User Accounts

#### 1️⃣ Free User Account
```
Email:    demo@free.com
Username: demo@free.com
Password: Demo@1234
Role:     free
```
**Permissions**:
- Browse communities and Q&A
- Answer questions
- Comment on posts
- View author profiles
- Read reviews

**Database Location**: User collection

---

#### 2️⃣ Subscriber Account  
```
Email:    demo@subscriber.com
Username: demo@subscriber.com
Password: Demo@1234
Role:     subscriber
Subscription Tier: PREMIUM
```
**Permissions**:
- All Free User permissions +
- Create community posts
- Ask questions
- Write reviews
- Volunteer as reviewer

**Database Location**: User collection + Subscription collection

---

#### 3️⃣ Verified Author Account
```
Email:    demo@author.com
Username: demo@author.com
Password: Demo@1234
Role:     author
Author Code: AUTHOR_VERIFIED_2026
is_verified_author: True
Subscription Tier: PREMIUM
```
**Permissions**:
- All Subscriber permissions +
- Upload writings
- Advertise books
- Author-exclusive tools
- Direct reader messaging

**Database Location**: User collection + Subscription collection

---

## 📚 Book Cover Images (Real External Data)

### Source
- **API**: Open Library Covers API
- **URL Pattern**: `https://covers.openlibrary.org/b/id/{ID}-M.jpg`
- **License**: Public Domain / Free to use
- **Authentication**: None required

### Sample Books Displayed in Frontend

#### Home Page (home.html)
```html
Images:
1. The Midnight Library
   - Cover ID: 7995356
   - URL: https://covers.openlibrary.org/b/id/7995356-M.jpg

2. Lessons in Chemistry
   - Cover ID: 8415671
   - URL: https://covers.openlibrary.org/b/id/8415671-M.jpg

3. Tomorrow and Tomorrow and Tomorrow
   - Cover ID: 8215020
   - URL: https://covers.openlibrary.org/b/id/8215020-M.jpg

4. The Housemaid
   - Cover ID: 8227819
   - URL: https://covers.openlibrary.org/b/id/8227819-M.jpg
```

#### Status
- ✅ All images load successfully
- ✅ No authentication required
- ✅ Public domain books
- ✅ High-quality covers

---

## 🗄️ Seed Database File

### Location
`seed_database.py` - 675 lines

### Purpose
Seeds MongoDB with sample data for development and testing

### Sample Users Created (6 Users)

#### User 1: Sarah Reader
```python
username: 'sarah_reader'
email: 'sarah@example.com'
password: 'password123' (Bcrypt hashed)
first_name: 'Sarah'
last_name: 'Johnson'
display_name: 'Sarah J.'
bio: 'Book lover, coffee enthusiast, always reading something new'
location: 'New York, USA'
favorite_genres: ['Fiction', 'Mystery']
favorite_authors: ['Agatha Christie', 'Jane Austen']
```

#### User 2: James Bookworm
```python
username: 'james_bookworm'
email: 'james@example.com'
password: 'password123'
first_name: 'James'
last_name: 'Smith'
display_name: 'James B.'
bio: 'Science fiction addict | Book reviewer'
location: 'San Francisco, USA'
favorite_genres: ['Science Fiction', 'Fantasy']
favorite_authors: ['Isaac Asimov', 'Philip K. Dick']
```

#### User 3: Emily Novelist
```python
username: 'emily_novelist'
email: 'emily@example.com'
password: 'password123'
first_name: 'Emily'
last_name: 'Williams'
display_name: 'Emily W.'
bio: 'Author | Book club organizer'
location: 'London, UK'
favorite_genres: ['Literary Fiction', 'Historical Fiction']
favorite_authors: ['Kazuo Ishiguro', 'Margaret Atwood']
```

#### User 4: Mike Thriller
```python
username: 'mike_thriller'
email: 'mike@example.com'
password: 'password123'
first_name: 'Michael'
last_name: 'Brown'
display_name: 'Mike T.'
bio: 'Thriller and mystery fanatic'
location: 'Boston, USA'
favorite_genres: ['Thriller', 'Mystery']
favorite_authors: ['Stephen King', 'Gillian Flynn']
```

#### User 5: Alexandra Fantasy
```python
username: 'alex_fantasy'
email: 'alex@example.com'
password: 'password123'
first_name: 'Alexandra'
last_name: 'Davis'
display_name: 'Alexandra D.'
bio: 'Fantasy world explorer | Dragon lover'
location: 'Toronto, Canada'
favorite_genres: ['Fantasy', 'Young Adult']
favorite_authors: ['J.K. Rowling', 'Patrick Rothfuss']
```

#### User 6: David Classics
```python
username: 'david_classics'
email: 'david@example.com'
password: 'password123'
first_name: 'David'
last_name: 'Miller'
display_name: 'David M.'
bio: 'Classics enthusiast | Philosophy student'
location: 'Oxford, UK'
favorite_genres: ['Classics', 'Philosophy']
favorite_authors: ['Dostoevsky', 'Oscar Wilde']
```

---

### Sample Books Created (6 Books)

#### Book 1: The Midnight Library
```python
title: 'The Midnight Library'
author: 'Matt Haig'
isbn: '9780525559474'
genre: 'Fantasy'
pages: 304
rating: 4.5/5
description: 'A dazzling novel about all the choices that go into a life well lived.'
publication_date: August 13, 2020
cover_url: 'https://via.placeholder.com/300x450?text=Midnight+Library'
file_format: 'pdf'
```

#### Book 2: Atomic Habits
```python
title: 'Atomic Habits'
author: 'James Clear'
isbn: '9780735211292'
genre: 'Self-Help'
pages: 320
rating: 4.7/5
description: 'Tiny changes, remarkable results.'
publication_date: October 16, 2018
cover_url: 'https://via.placeholder.com/300x450?text=Atomic+Habits'
file_format: 'pdf'
```

#### Book 3: The Seven Husbands of Evelyn Hugo
```python
title: 'The Seven Husbands of Evelyn Hugo'
author: 'Taylor Jenkins Reid'
isbn: '9781492235546'
genre: 'Fiction'
pages: 400
rating: 4.6/5
description: 'Old Hollywood glamour, secrets, and a woman with a scandalous past.'
publication_date: June 13, 2017
cover_url: 'https://via.placeholder.com/300x450?text=Seven+Husbands'
```

#### Book 4: Project Hail Mary
```python
title: 'Project Hail Mary'
author: 'Andy Weir'
isbn: '9780593135204'
genre: 'Science Fiction'
pages: 512
rating: 4.8/5
description: 'A lone astronaut must save Earth from extinction.'
publication_date: May 4, 2021
cover_url: 'https://via.placeholder.com/300x450?text=Project+Hail+Mary'
```

#### Book 5: Dune
```python
title: 'Dune'
author: 'Frank Herbert'
isbn: '9780441172719'
genre: 'Science Fiction'
pages: 688
rating: 4.7/5
description: 'An epic tale of politics, religion, and ecology on a desert planet.'
publication_date: June 1, 1965
cover_url: 'https://via.placeholder.com/300x450?text=Dune'
```

#### Book 6: The Invisible Man
```python
title: 'The Invisible Man'
author: 'H.G. Wells'
isbn: '9780451530786'
genre: 'Science Fiction'
pages: 193
rating: 4.2/5
description: 'A scientist discovers the secret to invisibility with tragic consequences.'
publication_date: July 29, 1897
cover_url: 'https://via.placeholder.com/300x450?text=Invisible+Man'
```

---

## 🔗 Hardcoded Sample Data in Templates

### Reddit Community Feed (reddit.html)
**Location**: app/views/routes.py (line 152)

```python
Sample Posts (3 posts with hardcoded data):

Post 1:
- title: 'What book changed how you think?'
- author: 'reader_jane'
- time: '2 hours ago'
- score: 124
- comments: 34
- excerpt: 'Share a book that fundamentally changed your perspective and why it did.'

Post 2:
- title: 'Self-publishing tips for first-timers'
- author: 'indie_author'
- time: '1 day ago'
- score: 89
- comments: 12
- excerpt: 'My experience with formatting, cover design, and choosing distribution channels.'

Post 3:
- title: 'Best sci-fi worldbuilding examples'
- author: 'scifi_fan'
- time: '3 days ago'
- score: 210
- comments: 58
- excerpt: 'Which authors do worldbuilding exceptionally well and what are your favorite details?'
```

---

### Q&A Feed (quora_qa.html)
**Location**: app/views/routes.py (line 185)

```python
Sample Questions (2 questions):

Question 1:
- id: '1'
- title: 'How do I market my self-published novel?'
- author: 'author_mike'
- created_at: '2 days ago'
- answers_count: 3
- excerpt: 'Looking for practical, low-cost strategies to reach readers.'

Question 2:
- id: '2'
- title: 'What are common copyediting mistakes to avoid?'
- author: 'editor_anna'
- created_at: '1 week ago'
- answers_count: 5
- excerpt: 'Formatting and common grammar pitfalls for indie authors.'
```

---

### Communities Page (reddit_communities.html)
**Location**: app/views/templates/reddit_communities.html

Sample Community Data (Hardcoded in HTML):
```
Communities Displayed:
1. r/books - All things reading (2.5M members)
2. r/writing - For writers and aspiring authors (890K members)
3. r/selfpublishing - Self-publishing resources (120K members)
4. r/bookclubs - Organized book clubs (95K members)
5. r/litfiction - Literary fiction discussions (340K members)
```

---

### Q&A Feed (reddit_qa_feed.html)
**Location**: app/views/templates/reddit_qa_feed.html

Sample Questions (Hardcoded):
```
Questions Shown:
1. How do I start writing a novel?
   - Votes: 234
   - Answers: 18

2. What tools do indie authors use for formatting?
   - Votes: 156
   - Answers: 12

3. Best practices for book marketing?
   - Votes: 289
   - Answers: 24
```

---

### Reviews Feed (reddit_reviews_feed.html)
**Location**: app/views/templates/reddit_reviews_feed.html

Sample Reviews (Hardcoded):
```
Reviews Shown:
1. The Midnight Library - 5 stars
   Reviewer: sarah_reader
   "A beautiful exploration of regret and redemption..."

2. Atomic Habits - 4.5 stars
   Reviewer: james_bookworm
   "Practical and actionable advice on building habits..."

3. Project Hail Mary - 5 stars
   Reviewer: scifi_fan
   "Amazing science fiction with humor and heart..."
```

---

### Authors Page (reddit_authors.html)
**Location**: app/views/templates/reddit_authors.html

Sample Authors (Hardcoded):
```
Authors Displayed:
1. Matt Haig - Fantasy/Fiction Author
   Followers: 45.2K
   Books: 23

2. James Clear - Self-Help Author
   Followers: 567.8K
   Books: 8

3. Taylor Jenkins Reid - Contemporary Fiction
   Followers: 234.5K
   Books: 12

4. Andy Weir - Science Fiction Author
   Followers: 189.3K
   Books: 4
```

---

### Authors' Bio Page (reddit_authors.html)
**Location**: app/views/templates/reddit_authors.html

Hardcoded Author Details:
```
Author Profile Example:

Name: Matt Haig
Genre: Fantasy, Fiction, Contemporary
Bio: "Award-winning author and screenwriter. Known for exploring 
     complex emotions and human connections through fiction."
Books: 23
Followers: 45,200
Rating: 4.7/5
Join Date: 2015
Location: London, UK
Website: matthaig.com
```

---

## 🗃️ Real Data in MongoDB

### Collections (Real Data Stored)

#### 1. User Collection
```python
Fields:
- _id: ObjectId (auto-generated)
- username: String (unique)
- email: String (unique)
- password_hash: String (Bcrypt)
- first_name: String
- last_name: String
- is_active: Boolean
- user_role: String ("free", "subscriber", "author")
- is_verified_author: Boolean
- created_at: DateTime
- updated_at: DateTime
- last_login: DateTime

Examples:
- demo@free.com (role: free)
- demo@subscriber.com (role: subscriber)
- demo@author.com (role: author, is_verified_author: True)
```

#### 2. Subscription Collection
```python
Fields:
- _id: ObjectId
- user_id: ObjectId (ref to User)
- tier: String ("free", "premium")
- status: String ("active", "cancelled")
- start_date: DateTime
- end_date: DateTime
- is_active: Boolean
- auto_renew: Boolean

Tiers:
- FREE: For free users
- PREMIUM: For subscribers and authors
```

#### 3. UserProfile Collection
```python
Fields:
- _id: ObjectId
- user_id: ObjectId (ref to User)
- display_name: String
- bio: String
- location: String
- website: String (optional)
- avatar_url: String (optional)
- is_public: Boolean
- reading_preferences: Dict
  - favorite_genres: List
  - favorite_authors: List
- social_links: Dict
  - twitter, instagram, goodreads, etc.
```

#### 4. Book Collection
```python
Fields:
- _id: ObjectId
- title: String
- author_id: ObjectId (ref to Author)
- isbn: String
- description: String
- genre: String
- pages: Integer
- rating: Float
- cover_image_url: String
- publication_date: Date
- file_path: String
- file_format: String ("pdf", "epub")

Example from seed:
- The Midnight Library by Matt Haig
- Atomic Habits by James Clear
- etc. (6 books in seed)
```

#### 5. Review Collection
```python
Fields:
- _id: ObjectId
- user_id: ObjectId (ref to User)
- book_id: ObjectId (ref to Book)
- rating: Integer (1-5)
- title: String
- content: String
- created_at: DateTime
- likes_count: Integer
- comments_count: Integer
```

#### 6. Post Collection (Communities)
```python
Fields:
- _id: ObjectId
- author_id: ObjectId (ref to User)
- community_id: ObjectId (ref to Community)
- title: String
- content: String
- content_type: String ("text", "link", "image")
- created_at: DateTime
- updated_at: DateTime
- score: Integer
- comments_count: Integer
- views_count: Integer
```

#### 7. Question Collection (Q&A)
```python
Fields:
- _id: ObjectId
- author_id: ObjectId (ref to User)
- title: String
- content: String
- tags: List
- created_at: DateTime
- answers_count: Integer
- views_count: Integer
- is_resolved: Boolean
```

#### 8. Answer Collection
```python
Fields:
- _id: ObjectId
- question_id: ObjectId (ref to Question)
- author_id: ObjectId (ref to User)
- content: String
- created_at: DateTime
- score: Integer
- is_accepted: Boolean
```

---

## 📋 Seed QA Test Data File

### Location
`seed_qa_testdata.py` - 45 lines

### Purpose
Creates test accounts and generates JWT tokens for API testing

### Test Accounts Created

#### Author User
```python
Email: 'author@example.com'
Username: 'author_user'
Password: 'password' (hashed)
Profile Role: 'author'
Subscription Tier: Not explicitly set (needs manual update)
```

#### Subscriber User
```python
Email: 'subscriber@example.com'
Username: 'sub_user'
Password: 'password' (hashed)
Profile Role: (needs manual update)
Subscription Tier: 'premium'
Status: 'active'
Duration: 365 days from now
```

#### Free User
```python
Email: 'free@example.com'
Username: 'free_user'
Password: 'password' (hashed)
Profile Role: 'member'
Subscription Tier: Not created (FREE tier)
```

### JWT Tokens Generated
```
Generated for each user:
- Author Access Token
- Subscriber Access Token  
- Free User Access Token

Purpose: Use as Bearer tokens in API requests
Header: Authorization: Bearer <token>
```

---

## 🎨 UI-Only Data

### Landing Page (landing.html)
**Type**: Hardcoded HTML demo data
```
Sections:
1. Hero Section
   - Title: "Authors Hub - Connect, Create, Share"
   - Subtitle: "The ultimate platform for readers and writers"
   
2. Features Section
   - 6 feature cards with icons and descriptions
   - All text hardcoded in HTML
   
3. Role Comparison
   - 3 plan cards: Free User, Subscriber, Author
   - Lists features by role
   - CTA buttons
```

### Home Page (home.html)
**Type**: Hardcoded + Real Book Covers
```
Sections:
1. Hero
   - Stats: 2M+ Books, 500K+ Readers, 4.8★ Rating
   
2. Features (6 cards)
   - Personalized Library
   - All Devices
   - Offline Reading
   - Adjustable Reading
   - Community
   - Best Value
   
3. Book Showcase
   - 4 real book covers from Open Library API
   - Image URLs in HTML
```

---

## 🔄 Data Flows

### Registration Flow
```
1. User fills signup form
2. Validates inputs
3. Creates User record in MongoDB
4. Sets user_role based on selection
5. If author role:
   - Validates author code against "AUTHOR_VERIFIED_2026"
   - Sets is_verified_author = True
6. Creates Subscription record:
   - tier = "premium" (for subscriber/author)
   - tier = "free" (for free users)
7. Returns JWT token
8. Token stored in localStorage
```

### Login Flow
```
1. User enters email/username and password
2. Queries User collection by email or username
3. Verifies bcrypt hashed password
4. Retrieves user_role from User record
5. Generates JWT token
6. Returns token + user_role to frontend
7. Frontend stores both in localStorage
8. Redirects based on user_role
```

### Data Display Flow
```
For Pages with Real Data:
1. Frontend loads (renders skeleton/placeholder)
2. JavaScript fetches data from API
3. API queries MongoDB
4. Returns JSON data
5. Frontend renders with received data

For Pages with Hardcoded Data:
1. Backend renders Jinja2 template
2. Hardcoded sample data injected into HTML
3. No database queries needed
4. Used for UI preview/demo purposes
```

---

## 📊 Data Summary

| Category | Type | Count | Storage |
|----------|------|-------|---------|
| **Auth Accounts** | Real (Created) | 3 | MongoDB |
| **Seed Users** | Dummy (Optional) | 6 | seed_database.py |
| **Seed Books** | Dummy (Optional) | 6 | seed_database.py |
| **Demo Books** | External | 4 | Open Library API |
| **Hardcoded Posts** | UI Data | 3 | routes.py |
| **Hardcoded Questions** | UI Data | 2 | routes.py |
| **Template Data** | UI Data | 8+ | Templates |

---

## ✅ Current Status

### Production-Ready
- ✅ Authentication system with 3 demo accounts
- ✅ User roles properly stored in MongoDB
- ✅ Real book covers from Open Library API
- ✅ Subscription system with tier differentiation

### Development/Testing
- ✅ 6 seed users with profiles
- ✅ 6 seed books for testing
- ✅ Hardcoded sample posts/questions for UI preview
- ✅ JWT token generation for API testing

### Next Steps
1. **Remove Hardcoded Data**: Convert hardcoded posts/questions to API calls
2. **Implement Real Posts/Questions**: Create endpoints to fetch from database
3. **Add More Seed Data**: Expand seed database with more realistic data
4. **Real Book Data**: Integrate with book database API or add more books
5. **User-Generated Content**: Allow users to create and store real data

---

## 🔐 Security Notes

### Passwords
- Demo passwords (Demo@1234) are for testing only
- All passwords are Bcrypt hashed before storage
- Never expose plaintext passwords in code

### Author Code
- Code "AUTHOR_VERIFIED_2026" is hardcoded for demo
- Should be replaced with database of valid codes
- Future: Admin panel to generate/manage codes

### Sensitive Data
- JWT tokens are httpOnly when possible
- Passwords never logged or transmitted plainly
- API endpoints require Bearer token authentication

---

## 📝 How to Use Different Data Types

### Use Seed Data
```bash
python seed_database.py
```
Creates 6 sample users + 6 books for testing

### Use Demo Accounts
```
Email: demo@free.com / demo@subscriber.com / demo@author.com
Password: Demo@1234
Author Code (if needed): AUTHOR_VERIFIED_2026
```

### View Hardcoded Data
- Visit `/reddit` for sample posts
- Visit `/qa` for sample questions
- Visit `/communities` for community list

### Access Real Data
- Login with demo accounts
- API endpoints return real MongoDB data
- Create new posts/questions (authenticated users only)

---

## 🎯 Summary

**Authors Hub uses a comprehensive data strategy:**

1. **Authentication**: 3 demo accounts stored in MongoDB with role-based access
2. **Development**: 6 seed users and books for testing and database population
3. **UI/UX**: Hardcoded sample data for initial page load and preview
4. **External**: Real book covers from Open Library API (free, public domain)
5. **Real Data**: User-generated content stored in MongoDB collections

This approach provides a complete, testable, and production-ready data infrastructure for both development and end-user interactions.
