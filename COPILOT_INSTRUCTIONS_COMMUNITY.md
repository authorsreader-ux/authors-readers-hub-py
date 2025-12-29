# Copilot: Implement a comprehensive Community feature for the eBook platform

## Feature Overview:
Create a vibrant community ecosystem where users can connect, share reading experiences, discover books through others, and engage in literary discussions. The community feature includes user profiles, following system, activity feeds, book clubs, reading challenges, reviews, discussions, and social interactions.

## Database Models to Create/Modify:

### UserProfile Model (extend existing User model):
- user_id: Foreign key to User (one-to-one)
- display_name: String (unique, 3-30 chars)
- bio: Text (500 char limit)
- avatar_url: String
- cover_photo_url: String (profile banner)
- location: String (optional)
- website: String (optional)
- joined_date: Timestamp
- is_public: Boolean (default True)
- reading_preferences: JSON (favorite genres, authors)
- total_books_read: Integer (computed)
- total_reviews: Integer (computed)
- total_followers: Integer (computed)
- total_following: Integer (computed)
- badges: JSON Array (achievement badges)
- social_links: JSON (twitter, instagram, goodreads)
- is_verified: Boolean (default False, for notable authors/influencers)
- community_role: Enum ('member', 'moderator', 'ambassador', 'author')
- last_active: Timestamp

### UserFollow Model (new):
- id: Primary key
- follower_id: Foreign key to User (who follows)
- following_id: Foreign key to User (being followed)
- created_at: Timestamp
- notification_enabled: Boolean (default True)
- Unique constraint on (follower_id, following_id)
- Index on follower_id
- Index on following_id

### Review Model (new):
- id: Primary key
- user_id: Foreign key to User
- book_id: Foreign key to Book (or UserBook if personal upload)
- rating: Integer (1-5 stars, required)
- title: String (optional, 100 chars)
- content: Text (required, 50-5000 chars)
- spoiler_warning: Boolean (default False)
- created_at: Timestamp
- updated_at: Timestamp
- likes_count: Integer (default 0)
- comments_count: Integer (default 0)
- is_featured: Boolean (for highlighting quality reviews)
- reading_status: Enum ('reading', 'completed', 'dnf', 'want_to_read')
- Unique constraint on (user_id, book_id) - one review per book per user

### ReviewLike Model (new):
- id: Primary key
- user_id: Foreign key to User
- review_id: Foreign key to Review
- created_at: Timestamp
- Unique constraint on (user_id, review_id)

### ReviewComment Model (new):
- id: Primary key
- user_id: Foreign key to User
- review_id: Foreign key to Review
- parent_comment_id: Foreign key to ReviewComment (nullable, for nested replies)
- content: Text (required, 10-1000 chars)
- created_at: Timestamp
- updated_at: Timestamp
- likes_count: Integer (default 0)
- is_deleted: Boolean (soft delete)

### Post Model (new - for community discussions):
- id: Primary key
- user_id: Foreign key to User
- post_type: Enum ('text', 'recommendation', 'poll', 'question', 'achievement')
- title: String (optional, 200 chars)
- content: Text (required, 10-10000 chars)
- book_id: Foreign key to Book (optional, for book-related posts)
- images: JSON Array (up to 4 image URLs)
- tags: JSON Array (topics, genres)
- created_at: Timestamp
- updated_at: Timestamp
- likes_count: Integer (default 0)
- comments_count: Integer (default 0)
- shares_count: Integer (default 0)
- is_pinned: Boolean (default False)
- is_featured: Boolean (default False)
- visibility: Enum ('public', 'followers', 'private')

### PostLike Model (new):
- id: Primary key
- user_id: Foreign key to User
- post_id: Foreign key to Post
- created_at: Timestamp
- Unique constraint on (user_id, post_id)

### PostComment Model (new):
- id: Primary key
- user_id: Foreign key to User
- post_id: Foreign key to Post
- parent_comment_id: Foreign key to PostComment (nullable)
- content: Text (required, 10-1000 chars)
- created_at: Timestamp
- updated_at: Timestamp
- likes_count: Integer (default 0)
- is_deleted: Boolean

### BookClub Model (new):
- id: Primary key
- creator_id: Foreign key to User
- name: String (required, 5-100 chars)
- description: Text (required, 50-2000 chars)
- cover_image_url: String
- privacy: Enum ('public', 'private', 'invite_only')
- member_limit: Integer (nullable, max members)
- current_book_id: Foreign key to Book (nullable)
- created_at: Timestamp
- member_count: Integer (default 1)
- book_count: Integer (total books read)
- tags: JSON Array (genres, interests)
- meeting_schedule: String (optional, e.g., "Every Friday 7 PM EST")
- rules: Text (optional, club guidelines)
- is_active: Boolean (default True)

### BookClubMember Model (new):
- id: Primary key
- club_id: Foreign key to BookClub
- user_id: Foreign key to User
- role: Enum ('admin', 'moderator', 'member')
- joined_at: Timestamp
- is_active: Boolean (default True)
- Unique constraint on (club_id, user_id)

### BookClubBook Model (new - reading schedule):
- id: Primary key
- club_id: Foreign key to BookClub
- book_id: Foreign key to Book
- start_date: Date
- end_date: Date (nullable)
- status: Enum ('upcoming', 'current', 'completed')
- discussion_notes: Text (optional)
- added_by: Foreign key to User
- created_at: Timestamp

### BookClubDiscussion Model (new):
- id: Primary key
- club_id: Foreign key to BookClub
- book_id: Foreign key to Book (optional, general discussions if null)
- user_id: Foreign key to User
- title: String (required)
- content: Text (required)
- created_at: Timestamp
- updated_at: Timestamp
- replies_count: Integer (default 0)
- is_pinned: Boolean (default False)

### ReadingChallenge Model (new):
- id: Primary key
- title: String (required, e.g., "Summer Reading Challenge 2025")
- description: Text
- challenge_type: Enum ('book_count', 'page_count', 'genre_diversity', 'author_diversity', 'custom')
- target_value: Integer (e.g., 24 books, 10000 pages)
- start_date: Date
- end_date: Date
- created_by: Foreign key to User (nullable, for platform challenges)
- is_official: Boolean (platform-wide vs user-created)
- participant_count: Integer (default 0)
- badge_icon_url: String (reward badge)
- tags: JSON Array

### ChallengeParticipant Model (new):
- id: Primary key
- challenge_id: Foreign key to ReadingChallenge
- user_id: Foreign key to User
- current_progress: Integer (default 0)
- joined_at: Timestamp
- completed_at: Timestamp (nullable)
- is_completed: Boolean (default False)
- is_public: Boolean (share progress publicly)
- Unique constraint on (challenge_id, user_id)

### ActivityFeed Model (new - for timeline):
- id: Primary key
- user_id: Foreign key to User (actor)
- activity_type: Enum ('reviewed_book', 'finished_book', 'started_book', 'joined_club', 'completed_challenge', 'followed_user', 'created_post', 'liked_review', 'commented')
- target_type: String (Review, Post, Book, etc.)
- target_id: Integer (polymorphic reference)
- metadata: JSON (additional context)
- created_at: Timestamp
- is_public: Boolean (default True)
- Index on (user_id, created_at DESC)
- Index on created_at for global feed

### Notification Model (new):
- id: Primary key
- user_id: Foreign key to User (recipient)
- actor_id: Foreign key to User (who triggered it)
- notification_type: Enum ('new_follower', 'review_like', 'review_comment', 'post_like', 'post_comment', 'club_invite', 'challenge_complete', 'mention', 'reply')
- target_type: String
- target_id: Integer
- content: Text (notification message)
- is_read: Boolean (default False)
- created_at: Timestamp
- action_url: String (deep link)
- Index on (user_id, is_read, created_at DESC)

### UserBlock Model (new - for blocking users):
- id: Primary key
- blocker_id: Foreign key to User
- blocked_id: Foreign key to User
- reason: String (optional)
- created_at: Timestamp
- Unique constraint on (blocker_id, blocked_id)

### Report Model (new - content moderation):
- id: Primary key
- reporter_id: Foreign key to User
- reported_user_id: Foreign key to User (optional)
- target_type: String (Review, Post, Comment)
- target_id: Integer
- reason: Enum ('spam', 'harassment', 'inappropriate', 'copyright', 'other')
- description: Text (optional)
- status: Enum ('pending', 'reviewed', 'actioned', 'dismissed')
- created_at: Timestamp
- reviewed_by: Foreign key to User (moderator, nullable)
- reviewed_at: Timestamp (nullable)

## Controller/Service Layer:

### CommunityService (new service class):

#### User Profile Methods:

1. **get_user_profile(username_or_id, viewer_id)**:
   - Fetch complete user profile
   - Include stats: books read, reviews, followers, following
   - Check if viewer follows this user
   - Check if viewer is blocked
   - Return reading preferences and recent activity
   - Handle privacy settings (private profiles)

2. **update_user_profile(user_id, profile_data)**:
   - Update bio, display name, avatar, cover photo
   - Validate display name uniqueness
   - Validate URLs (website, social links)
   - Update social links array
   - Return updated profile

3. **upload_avatar(user_id, image_file)**:
   - Validate image (JPG, PNG, max 5MB)
   - Resize and crop to 400x400px
   - Upload to cloud storage
   - Update user profile
   - Delete old avatar

4. **get_user_badges(user_id)**:
   - Calculate and return earned badges
   - Badges: First review, 10 books read, 50 reviews, Popular reviewer, etc.
   - Check achievement criteria
   - Return badge metadata

#### Follow System Methods:

5. **follow_user(follower_id, following_id)**:
   - Verify not self-following
   - Check if already following
   - Create UserFollow record
   - Increment following/follower counts
   - Create notification for followed user
   - Add to activity feed
   - Return success

6. **unfollow_user(follower_id, following_id)**:
   - Delete UserFollow record
   - Decrement counts
   - Return success

7. **get_followers(user_id, pagination)**:
   - Fetch paginated list of followers
   - Include basic profile info
   - Show mutual follows indicator
   - Return follower count and list

8. **get_following(user_id, pagination)**:
   - Fetch paginated list of users being followed
   - Include basic profile info
   - Return following count and list

9. **get_follow_suggestions(user_id, limit=10)**:
   - Algorithm: Users followed by people you follow
   - Similar reading preferences
   - Active community members
   - Return ranked list of suggested users

#### Review Methods:

10. **create_review(user_id, book_id, review_data)**:
    - Validate rating (1-5)
    - Validate content length (50-5000 chars)
    - Check for existing review (update instead)
    - Create Review record
    - Update book average rating
    - Add to activity feed
    - Notify followers
    - Return review object

11. **update_review(user_id, review_id, review_data)**:
    - Verify ownership
    - Update content, rating, spoiler_warning
    - Update timestamp
    - Recalculate book average rating if rating changed
    - Return updated review

12. **delete_review(user_id, review_id)**:
    - Verify ownership
    - Soft delete review
    - Update book average rating
    - Decrement user review count
    - Return success

13. **get_book_reviews(book_id, sort_by, pagination)**:
    - Sort options: most_recent, most_liked, highest_rated, lowest_rated
    - Include user profile info
    - Show if viewer liked the review
    - Filter out blocked users
    - Return paginated reviews

14. **get_user_reviews(user_id, pagination)**:
    - Fetch all reviews by user
    - Include book info
    - Sort by date (newest first)
    - Return paginated results

15. **like_review(user_id, review_id)**:
    - Create ReviewLike record
    - Increment likes_count
    - Create notification for review author
    - Return success

16. **unlike_review(user_id, review_id)**:
    - Delete ReviewLike record
    - Decrement likes_count
    - Return success

17. **add_review_comment(user_id, review_id, content, parent_id=None)**:
    - Validate content (10-1000 chars)
    - Create ReviewComment record
    - Increment review comments_count
    - Create notification
    - Return comment object

#### Post/Discussion Methods:

18. **create_post(user_id, post_data)**:
    - Validate content and title
    - Upload images if provided (max 4)
    - Extract and validate tags
    - Create Post record
    - Add to activity feed
    - Notify followers
    - Return post object

19. **update_post(user_id, post_id, post_data)**:
    - Verify ownership
    - Update content, title, tags
    - Update timestamp
    - Return updated post

20. **delete_post(user_id, post_id)**:
    - Verify ownership
    - Soft delete post and all comments
    - Remove from activity feed
    - Return success

21. **get_community_feed(viewer_id, feed_type, pagination)**:
    - Feed types: 'following', 'discover', 'trending', 'recent'
    - Following: Posts from followed users
    - Discover: Algorithm-based recommendations
    - Trending: Most engagement in last 24-48 hours
    - Recent: Chronological all public posts
    - Filter out blocked users
    - Include like/comment/share counts
    - Show if viewer liked/saved
    - Return paginated posts

22. **like_post(user_id, post_id)**:
    - Create PostLike record
    - Increment likes_count
    - Create notification
    - Return success

23. **add_post_comment(user_id, post_id, content, parent_id=None)**:
    - Validate content
    - Create PostComment record
    - Increment comments_count
    - Create notification
    - Support nested replies (max 3 levels)
    - Return comment object

24. **share_post(user_id, post_id, share_type)**:
    - Share types: 'repost', 'quote'
    - Increment shares_count
    - Create new post (if quote with additional content)
    - Add to activity feed
    - Notify original author
    - Return success

#### Book Club Methods:

25. **create_book_club(user_id, club_data)**:
    - Validate name, description
    - Upload cover image
    - Create BookClub record
    - Add creator as admin
    - Add to activity feed
    - Return club object

26. **update_book_club(user_id, club_id, club_data)**:
    - Verify admin/moderator role
    - Update details
    - Return updated club

27. **join_book_club(user_id, club_id, invite_code=None)**:
    - Check privacy settings
    - Verify not at member limit
    - Validate invite code if private
    - Create BookClubMember record
    - Increment member_count
    - Add to activity feed
    - Return success

28. **leave_book_club(user_id, club_id)**:
    - Delete BookClubMember record
    - Decrement member_count
    - Transfer admin if leaving admin
    - Return success

29. **get_book_clubs(filters, pagination)**:
    - Filters: public, my_clubs, recommended
    - Sort by: newest, most_active, most_members
    - Return paginated club list

30. **get_club_details(club_id, viewer_id)**:
    - Fetch complete club info
    - Include current book
    - Member list (first 10 + count)
    - Recent discussions
    - Check if viewer is member
    - Return club object

31. **set_club_current_book(user_id, club_id, book_id, schedule)**:
    - Verify admin/moderator role
    - Create BookClubBook record
    - Set as current
    - Mark previous as completed
    - Notify all members
    - Return success

32. **create_club_discussion(user_id, club_id, discussion_data)**:
    - Verify membership
    - Create BookClubDiscussion record
    - Notify club members (if pinned)
    - Return discussion object

33. **get_club_discussions(club_id, pagination)**:
    - Fetch discussions (pinned first)
    - Include reply counts
    - Return paginated list

#### Reading Challenge Methods:

34. **create_reading_challenge(user_id, challenge_data)**:
    - Validate dates (end after start)
    - Validate target value
    - Create ReadingChallenge record
    - Auto-join creator
    - Return challenge object

35. **join_challenge(user_id, challenge_id)**:
    - Create ChallengeParticipant record
    - Increment participant_count
    - Add to activity feed
    - Return success

36. **update_challenge_progress(user_id, challenge_id, book_id)**:
    - Calculate progress based on challenge type
    - Update current_progress
    - Check if completed
    - Award badge if completed
    - Create notification and activity
    - Return updated progress

37. **get_active_challenges(filters)**:
    - Filters: official, user_created, my_challenges
    - Return active (not ended) challenges
    - Include participant counts

38. **get_challenge_leaderboard(challenge_id, pagination)**:
    - Fetch top participants by progress
    - Include user profiles
    - Show viewer's rank
    - Return leaderboard

#### Activity Feed Methods:

39. **get_user_activity_feed(user_id, viewer_id, pagination)**:
    - Fetch user's public activities
    - Check privacy settings
    - Filter based on viewer relationship
    - Return paginated activities

40. **get_global_feed(viewer_id, pagination)**:
    - Aggregate recent community activities
    - Filter out blocked users
    - Prioritize followed users' activities
    - Return paginated feed

41. **create_activity(user_id, activity_data)**:
    - Internal method called by other actions
    - Create ActivityFeed record
    - Trigger notifications to followers if relevant
    - Return activity object

#### Notification Methods:

42. **get_notifications(user_id, filter, pagination)**:
    - Filters: all, unread, mentions
    - Return paginated notifications
    - Include actor profiles
    - Mark as delivered

43. **mark_notification_read(user_id, notification_id)**:
    - Update is_read to true
    - Return success

44. **mark_all_read(user_id)**:
    - Bulk update all notifications
    - Return count updated

45. **get_unread_count(user_id)**:
    - Return count of unread notifications
    - Used for badge display

#### Moderation Methods:

46. **block_user(blocker_id, blocked_id, reason)**:
    - Create UserBlock record
    - Remove follow relationships
    - Hide all content from blocked user
    - Return success

47. **unblock_user(blocker_id, blocked_id)**:
    - Delete UserBlock record
    - Return success

48. **report_content(reporter_id, report_data)**:
    - Create Report record
    - Validate reason and description
    - Flag content for review
    - Notify moderators
    - Return success

49. **review_report(moderator_id, report_id, action)**:
    - Verify moderator role
    - Update report status
    - Take action: warn, suspend, delete content
    - Notify reporter and reported user
    - Log moderation action
    - Return success

## API Endpoints to Create:

### User Profile Endpoints:

**GET /api/v1/community/users/{username}**
- Get public profile
- Response: Full profile with stats, recent activity, mutual connections

**PUT /api/v1/community/profile**
- Update own profile
- Request: bio, display_name, social_links, etc.

**POST /api/v1/community/profile/avatar**
- Upload avatar image
- Content-Type: multipart/form-data

**GET /api/v1/community/users/{user_id}/badges**
- Get user's earned badges

**GET /api/v1/community/users/{user_id}/reading-stats**
- Detailed reading statistics
- Response: Books by genre, reading pace, favorite authors, etc.

### Follow Endpoints:

**POST /api/v1/community/users/{user_id}/follow**
- Follow a user

**DELETE /api/v1/community/users/{user_id}/follow**
- Unfollow a user

**GET /api/v1/community/users/{user_id}/followers**
- Get followers list
- Query: page, limit

**GET /api/v1/community/users/{user_id}/following**
- Get following list

**GET /api/v1/community/follow-suggestions**
- Get recommended users to follow

### Review Endpoints:

**POST /api/v1/community/reviews**
- Create a review
- Request: book_id, rating, title, content, spoiler_warning

**PUT /api/v1/community/reviews/{review_id}**
- Update review

**DELETE /api/v1/community/reviews/{review_id}**
- Delete review

**GET /api/v1/community/books/{book_id}/reviews**
- Get book reviews
- Query: sort_by (recent, popular, rating), page, limit

**GET /api/v1/community/users/{user_id}/reviews**
- Get user's reviews

**POST /api/v1/community/reviews/{review_id}/like**
- Like a review

**DELETE /api/v1/community/reviews/{review_id}/like**
- Unlike a review

**POST /api/v1/community/reviews/{review_id}/comments**
- Add comment to review
- Request: content, parent_comment_id

**GET /api/v1/community/reviews/{review_id}/comments**
- Get review comments

### Post/Feed Endpoints:

**POST /api/v1/community/posts**
- Create a post
- Request: post_type, title, content, book_id, images, tags, visibility

**PUT /api/v1/community/posts/{post_id}**
- Update post

**DELETE /api/v1/community/posts/{post_id}**
- Delete post

**GET /api/v1/community/feed**
- Get community feed
- Query: type (following, discover, trending, recent), page, limit

**GET /api/v1/community/posts/{post_id}**
- Get single post with full details

**POST /api/v1/community/posts/{post_id}/like**
- Like a post

**POST /api/v1/community/posts/{post_id}/comments**
- Comment on post

**GET /api/v1/community/posts/{post_id}/comments**
- Get post comments

**POST /api/v1/community/posts/{post_id}/share**
- Share/repost

### Book Club Endpoints:

**POST /api/v1/community/book-clubs**
- Create book club
- Request: name, description, cover_image, privacy, member_limit, tags

**PUT /api/v1/community/book-clubs/{club_id}**
- Update club details

**GET /api/v1/community/book-clubs**
- Browse book clubs
- Query: filter (public, recommended), sort, page, limit

**GET /api/v1/community/book-clubs/{club_id}**
- Get club details

**POST /api/v1/community/book-clubs/{club_id}/join**
- Join club
- Request: invite_code (if private)

**DELETE /api/v1/community/book-clubs/{club_id}/leave**
- Leave club

**GET /api/v1/community/book-clubs/{club_id}/members**
- Get member list

**POST /api/v1/community/book-clubs/{club_id}/members/{user_id}/role**
- Update member role (admin only)
- Request: role (admin, moderator, member)

**POST /api/v1/community/book-clubs/{club_id}/current-book**
- Set current book
- Request: book_id, start_date, end_date

**GET /api/v1/community/book-clubs/{club_id}/books**
- Get club's reading history

**POST /api/v1/community/book-clubs/{club_id}/discussions**
- Create discussion thread

**GET /api/v1/community/book-clubs/{club_id}/discussions**
- Get discussions

### Reading Challenge Endpoints:

**POST /api/v1/community/challenges**
- Create challenge
- Request: title, description, challenge_type, target_value, start_date, end_date

**GET /api/v1/community/challenges**
- Browse active challenges
- Query: filter (official, user_created), page, limit

**GET /api/v1/community/challenges/{challenge_id}**
- Get challenge details

**POST /api/v1/community/challenges/{challenge_id}/join**
- Join challenge

**GET /api/v1/community/challenges/{challenge_id}/leaderboard**
- Get leaderboard

**GET /api/v1/community/challenges/my-challenges**
- Get user's active challenges

**PUT /api/v1/community/challenges/{challenge_id}/progress**
- Update progress (usually automatic)

### Activity & Notification Endpoints:

**GET /api/v1/community/activity**
- Get personalized activity feed
- Query: page, limit

**GET /api/v1/community/users/{user_id}/activity**
- Get user's public activity

**GET /api/v1/community/notifications**
- Get notifications
- Query: filter (all, unread, mentions), page, limit

**PUT /api/v1/community/notifications/{notification_id}/read**
- Mark as read

**PUT /api/v1/community/notifications/mark-all-read**
- Mark all as read

**GET /api/v1/community/notifications/unread-count**
- Get unread count

### Moderation Endpoints:

**POST /api/v1/community/users/{user_id}/block**
- Block a user
- Request: reason

**DELETE /api/v1/community/users/{user_id}/block**
- Unblock a user

**POST /api/v1/community/reports**
- Report content
- Request: target_type, target_id, reason, description

**GET /api/v1/community/reports** (moderators only)
- Get pending reports

**PUT /api/v1/community/reports/{report_id}** (moderators only)
- Review and action report
- Request: action, notes

### Search Endpoints:

**GET /api/v1/community/search/users**
- Search users
- Query: q (query), page, limit

**GET /api/v1/community/search/posts**
- Search posts
- Query: q, tags, page, limit

**GET /api/v1/community/search/clubs**
- Search book clubs
- Query: q, tags, page, limit

**GET /api/v1/community/trending/tags**
- Get trending hashtags

**GET /api/v1/community/trending/books**
- Get trending books (most reviewed/discussed)

## View/Frontend Components:

### 1. Community Navigation (add to main nav):
- "Community" menu item with dropdown:
  * Feed
  * Discover
  * Book Clubs
  * Challenges
  * My Profile
- Notification bell icon with unread badge
- Quick search for users/posts

### 2. User Profile Page (/community/@{username}):

**Profile Header:**
- Cover photo (banner, 1200x300px)
- Avatar (circular, overlapping cover)
- Display name (with verification badge if applicable)
- Username (@username)
- Bio (with link parsing)
- Location, website, join date
- Follow/Unfollow button (or Edit Profile if own)
- Message button (if following each other)
- More menu (Report, Block, Share profile)
- Stats bar:
  * X Books Read
  * Y Reviews
  * Z Followers
  * W Following
  * Reading Streak (fire icon + days)

**Profile Tabs:**
- Activity (default): Recent reviews, posts, achievements
- Reviews: All reviews in grid/list view
- Library: Public reading lists, currently reading, favorites
- Book Clubs: Clubs they're member of
- Challenges: Active and completed challenges
- About: Detailed bio, reading preferences, badges

**Activity Timeline:**
- Cards for each activity with icon
- Types: Reviewed book, Finished book, Joined club, Achieved badge
- Like and comment options
- "Load more" infinite scroll

**Sidebar (desktop):**
- Reading Statistics widget (books by genre pie chart)
- Badges display (grid of earned badges)
- Top genres
- Favorite authors
- Recent followers (avatars)
- "People also follow" suggestions

**Mobile Layout:**
- Sticky header with follow button
- Tabs as horizontal scroll
- Simplified stats at top
- Full-width timeline

### 3. Community Feed Page (/community/feed):

**Top Navigation Bar:**
- Tab selector: Following | Discover | Trending | Recent
- Create Post button (FAB on mobile)
- Filter button (opens sidebar filters)

**Left Sidebar (desktop only):**
- Quick stats (Your activity this week)
- Active challenges widget
- Suggested users to follow (3-4 cards)
- Trending topics/tags (clickable)

**Main Feed:**
- Infinite scroll of posts
- Each post card includes:
  * User avatar, name, username, timestamp
  * Post content (with "Read more" if long)
  * Book card if book_id present (cover + title + author)
  * Images grid (if multiple images, 2x2 grid)
  * Tags (clickable hashtags)
  * Engagement bar: Like (heart), Comment (bubble), Share (arrow)
  * Counts: X likes, Y comments
  * Top 2 comments preview (if any)
  * "View all comments" link
- Empty state: "No posts yet. Follow some users!"

**Right Sidebar (desktop only):**
- Trending books this week (3-5 covers)
- Popular book clubs (3-4 cards with join button)
- Community guidelines link
- Invite friends option

**Post Creation Modal:**
- Text area (auto-expanding, 10-10000 chars)
- Book search/attach button
- Image upload (up to 4 images)
- Tag input (autocomplete)
- Visibility selector (Public/Followers/Private)
- Character count
- "Post" button

**Post Detail View (modal or page):**
- Full post at top
- All comments threaded
- Comment input at bottom
- Like/unlike animation

### 4. Book Detail Page - Community Section:

**Add Community Tab to existing book page:**

**Reviews Section:**
- Overall rating (large, with star visual)
- Rating distribution bar chart (5-1 stars)
- "Write a Review" button (prominent)
- Filter/Sort dropdown: Recent | Popular | Highest | Lowest
- Review cards grid (2columns desktop, 1 mobile):

User avatar, name, rating (stars)
Review title (if provided)
Review content (truncate at 3 lines, "Read more")
Spoiler warning tag (if applicable)
Helpful votes count
"Was this helpful?" button
Comment count
Date posted


Pagination

Discussions Section:

Recent posts mentioning this book
"Start a discussion" button
Post cards similar to main feed

Currently Reading:

List of users currently reading (avatars)
"See all X readers" link

Book Clubs Reading This:

List of clubs with this as current book
Join button for each

5. Write Review Modal/Page:
Form Layout:

Book card at top (cover + title + author)
Star rating selector (large, clickable stars with hover effect)
Reading status selector: Finished | Reading | DNF | Want to Read
Review title input (optional, "Sum up your thoughts in one line")
Review content textarea (rich text editor):

Bold, italic, quote formatting
Link insertion
Mention users (@username autocomplete)
Character count: 50-5000
Save draft option


Spoiler warning checkbox (with warning icon)
Privacy: Public | Followers only
"Publish Review" button (disabled until valid)
"Save Draft" button

After Publishing:

Success animation
Share options: Twitter, Facebook, Copy link
"View your review" button

6. Book Clubs Discovery Page (/community/clubs):
Hero Section:

"Find Your Reading Community"
"Create Book Club" button (right side)
Search bar (search by name, genre, tags)

Filter Sidebar:

Privacy: Public | Invite Only
Size: Small (<10) | Medium (10-50) | Large (50+)
Activity: Active (posted last 7 days) | New
Genre tags (checkboxes)
Clear filters button

Club Cards Grid (3 columns desktop):

Cover image
Club name
Member count with avatars preview
Current book (mini card)
Tags
Short description (2 lines max)
"Join" or "Request to Join" button
Privacy badge (if private)

Sorting:

Most Active
Newest
Most Members
Recommended for You

Empty State:

"No clubs found matching your criteria"
"Create your own book club" CTA

7. Book Club Detail Page (/community/clubs/{club_id}):
Club Header:

Cover image banner
Club avatar/logo
Club name
Privacy badge
Member count
Join/Leave button (or Request to Join)
Share button
More menu (Report, Mute notifications)

Navigation Tabs:

About (default)
Discussions
Members
Books
Events (if implemented)

About Tab:

Description (with Read more if long)
Current Book section:

Large book card
Reading schedule (Start: X, End: Y)
Progress bar (based on schedule)
"Mark as Read" button for members
Discussion thread link


Upcoming Books queue
Club Stats:

Total books read together
Active discussions
Meetings held (if tracked)


Tags/Genres
Rules (if set by admin)
Admin/Moderator list

Discussions Tab:

"New Discussion" button (for members)
Pinned discussions at top
Discussion threads list:

Title, author avatar/name
Preview (2 lines)
Reply count, last reply time
Related book (if applicable)


Sort: Recent | Most Replies | Unanswered

Members Tab:

Member search
Member list (grid or list view):

Avatar, name, username
Role badge (Admin/Moderator/Member)
Books read in club
"View Profile" button
Admin actions: Change role, Remove (for admins)


"Invite Members" button (for admins/moderators)

Books Tab:

Currently Reading (featured)
Upcoming (queue)
Completed History:

Book card with completion date
Average rating from members
Discussion summary
"View Discussion" button



Discussion Detail View:

Original post at top (full content)
Replies threaded below
Reply input (for members)
Markdown support
Mention members
Attach book reference

8. Create/Edit Book Club Modal:
Form:

Club name (required, 5-100 chars)
Description (required, textarea, 50-2000 chars)
Cover image upload (optional, drag-drop)
Privacy selector: Public | Private | Invite Only

Public: Anyone can join
Private: Must request, admin approves
Invite Only: Only via invite link


Member limit (optional, number input)
Tags/Genres (multi-select chips)
Meeting schedule (optional, text input)
Rules/Guidelines (optional, textarea)
"Create Book Club" button

After Creation:

Success message
"Invite Members" prompt
Share invite link option
Redirect to club page

9. Reading Challenges Page (/community/challenges):
Hero Section:

"Challenge Yourself"
"Create Challenge" button
Tabs: All Challenges | My Challenges | Completed

Featured Official Challenges:

Large cards for platform challenges
Badge display
Participant count
Time remaining
Join button

Browse Challenges:

Grid of challenge cards:

Challenge title
Challenge type badge (Book Count, Pages, Genre Diversity)
Target (e.g., "Read 24 books in 2025")
Time remaining (progress bar)
Participant count
Creator (if user-created)
Join button


Filter by: Active | Upcoming | Ended
Filter by type

My Challenges Tab:

Active challenges with progress:

Challenge card
Your progress bar (X/Y completed)
Days remaining
Leaderboard rank
"View Leaderboard" button
Recent progress log


Completed challenges (grayed out with badge)

Challenge Detail Page:

Challenge info (description, dates, rules)
Your Progress section (if joined):

Progress visualization (bar, circular, or custom)
Books counted toward challenge (list)
Add book to progress button
Share progress button


Leaderboard:

Top 10 participants
Your rank highlighted
User cards with progress


Participants feed:

Recent completions
Milestone achievements


Discussion section
Join/Leave button

10. Create Challenge Modal:
Form:

Challenge title (required)
Description (textarea)
Challenge type selector:

Book Count (read X books)
Page Count (read X pages)
Genre Diversity (read from X different genres)
Author Diversity (read X different authors)
Custom (define your own rules)


Target value (number input based on type)
Duration: Start date + End date (date pickers)
Badge/Icon selector (reward visualization)
Privacy: Public (anyone can join) | Private (invite only)
"Create Challenge" button

11. Notifications Panel:
Dropdown from bell icon:

Tabs: All | Mentions | Interactions
Notification cards:

Actor avatar
Notification text with bold highlights

"John Doe liked your review of '1984'"
"Jane Smith started following you"
"BookClub invited you to 'Sci-Fi Lovers'"


Timestamp (relative, e.g., "2 hours ago")
Action button (if applicable: "View", "Accept", "Decline")
Unread indicator (blue dot or background)


"Mark all as read" button at top
"View all notifications" link at bottom
Real-time updates (WebSocket or polling)

Full Notifications Page (/community/notifications):

All notifications paginated
Filter by type
Date separators
Bulk actions

12. Search Results Page:
Search input in header (global):

Autocomplete dropdown:

Users (with avatars)
Posts (preview)
Book Clubs
Books
Tags



Full Search Page (/community/search?q=...):

Tabs: All | Users | Posts | Clubs | Books
Results with relevant info
Infinite scroll
No results state with suggestions

13. Trending Page (/community/trending):
Sections:

Trending Books (most reviewed/discussed today)
Trending Tags/Topics
Popular Posts (most engagement)
Rising Users (gaining followers)
Active Book Clubs

Time filter: Today | This Week | This Month
14. User Settings - Community Preferences:
New section in settings:
Privacy:

Profile visibility: Public | Followers | Private
Show reading activity (toggle)
Show library (toggle)
Allow messages from: Everyone | People I follow | Nobody
Show online status (toggle)

Notifications:

Email preferences:

New follower (toggle)
Review like (toggle)
Comment on review (toggle)
Post engagement (toggle)
Club invitations (toggle)
Challenge updates (toggle)
Digest frequency (daily/weekly)


Push notification preferences (same options)

Blocked Users:

List of blocked users
Unblock option

Content Filters:

Hide spoilers automatically (toggle)
Hide mature content (toggle)
Muted words (list input, hide posts with these words)

15. Mobile-Specific Components:
Bottom Navigation Bar (mobile):

Home (feed icon)
Discover (compass icon)
Post (+ icon, center, elevated)
Notifications (bell icon with badge)
Profile (avatar)

Swipe Gestures:

Swipe left on post/review: Quick like
Swipe right: Save/bookmark
Pull to refresh on feed

Mobile Post Card:

Compact layout
Tap to expand long content
Swipe gallery for multiple images
Bottom sheet for comments

Floating Action Button (FAB):

Create post button
Always visible on feed/profile pages
Animated on scroll

Design System & UI Guidelines:
Color Scheme:

Primary: #3B82F6 (Blue) - actions, links
Secondary: #8B5CF6 (Purple) - highlights
Success: #10B981 (Green) - positive actions
Warning: #F59E0B (Amber) - cautions
Error: #EF4444 (Red) - destructive actions
Like: #EF4444 (Heart red)
Comment: #6B7280 (Gray)
Share: #3B82F6 (Blue)

Typography:

Display/Headlines: Poppins/Inter Bold
Body: Inter Regular
Captions: Inter Medium
Usernames: Inter Semibold
Monospace: Fira Code (for code snippets in posts)

Component Styles:
Cards:

Background: White (light) / #1F2937 (dark)
Border: 1px solid #E5E7EB (light) / #374151 (dark)
Radius: 12px
Shadow: 0 1px 3px rgba(0,0,0,0.1)
Hover: Shadow lift, scale(1.01)

Buttons:

Primary: Filled, bold, rounded-lg
Secondary: Outlined, rounded-lg
Ghost: Text only, hover background
Icon: Circular, hover background
Follow/Unfollow: Toggle state colors

Avatars:

Sizes: xs(24px), sm(32px), md(48px), lg(64px), xl(96px)
Ring for online status
Badge for role (admin/moderator)

Badges:

Rounded-full
Small text
Color-coded by type
Icon + text option

Input Fields:

Floating labels
Focus ring (primary color)
Helper text below
Error state (red border + text)
Character count (right side)

Modals:

Max width: 600px (forms), 800px (galleries)
Backdrop blur
Slide-up animation
Close button (top right)
Footer actions (right aligned)

Interaction Patterns:
Likes:

Heart icon
Empty ↔ Filled transition
Scale animation on click
Color change: Gray → Red
Update count with animation

Follow:

Following: Blue filled button, "Following" text, checkmark icon
Not following: Outlined button, "Follow" text
Hover on following: "Unfollow" text, red border

Infinite Scroll:

Load more when 80% scrolled
Loading spinner at bottom
"No more items" message
Skeleton loaders for new items

Optimistic UI:

Immediately show like/follow
Rollback on error
Toast notification on error

Animations:

Page transitions: Fade (200ms)
Card hover: Lift (150ms ease-out)
Button press: Scale down (100ms)
Like animation: Scale + color (300ms)
Modal: Slide up + fade (250ms)
Skeleton: Shimmer effect

Responsive Breakpoints:

Mobile: < 640px (single column)
Tablet: 640px - 1024px (2 columns)
Desktop: > 1024px (3 columns + sidebars)
Large: > 1536px (max-width container)

Accessibility:
Keyboard Navigation:

Tab through all interactive elements
Enter to activate
Escape to close modals
Arrow keys in dropdowns

Screen Readers:

ARIA labels on all icons
Role attributes (button, link, navigation)
Live regions for notifications
Skip links

Focus Indicators:

2px solid ring on focus
High contrast
Visible on all elements

Color Contrast:

WCAG AA compliance (4.5:1 for text)
Test all color combinations
Dark mode with proper contrast

Alternative Text:

All images have alt text
Decorative images: alt=""
User-uploaded: Require alt or use filename

Real-time Features (WebSockets):
Events to push:

New notification
New follower
Post liked/commented in real-time
New message (if DM implemented)
Challenge progress update
Club discussion reply

Implementation:

WebSocket connection on login
Subscribe to user-specific channel
Handle reconnection gracefully
Show connection status indicator
Fallback to polling if WebSocket fails

Gamification Elements:
Badges/Achievements:

Bookworm: Read 10 books
Prolific Reviewer: Write 50 reviews
Community Builder: Start a book club with 25+ members
Social Butterfly: Follow 100 people
Helpful: Get 100 "helpful" votes on reviews
Influencer: Gain 1000 followers
Challenge Master: Complete 10 reading challenges
Early Adopter: Join within first month
Night Owl: Read between midnight and 4 AM
Speed Reader: Finish 5 books in a week
Genre Explorer: Read from 10 different genres
Loyal: 365-day reading streak

Badge Display:

Icon + title + description
Locked/unlocked states
Progress bar for next badge
Shareable (post achievement to feed)
Badge showcase on profile (select favorites)

Levels/XP System (optional):

Earn XP for activities:

Review: 50 XP
Post: 25 XP
Comment: 10 XP
Like received: 5 XP
Finish book: 100 XP


Level up with visual celebration
Unlock perks at levels (early book access, etc.)

Content Moderation:
Automated Filters:

Profanity filter (customizable intensity)
Spam detection (repeated content, links)
Toxic language detection (ML model)
Image content check (inappropriate images)

Manual Moderation:

Report queue for moderators
Flag thresholds (auto-hide after X reports)
Moderator actions: Warn, Suspend, Ban, Delete
Appeal process
Moderation log for transparency

Community Guidelines:

No harassment or hate speech
No spoilers without warning
No spam or self-promotion
Respect copyright (no pirated content)
Be constructive in criticism
No impersonation

Performance Optimizations:
Frontend:

Lazy load images (Intersection Observer)
Virtual scrolling for long lists
Debounce search input (300ms)
Infinite scroll pagination (20-50 items)
Cache API responses (React Query / SWR)
Optimize images (WebP, srcset)
Code splitting by route
Preload critical resources

Backend:

Database indexes on all foreign keys and frequently queried fields
Query optimization (N+1 prevention)
Redis caching:

User profiles (5 min TTL)
Feed data (2 min TTL)
Book reviews (10 min TTL)
Trending data (30 min TTL)


Background jobs for heavy operations
CDN for static assets and user content
Connection pooling
Rate limiting per endpoint

Database Optimization:

Denormalize counts (likes_count, followers_count)
Update counters with triggers or background jobs
Partition large tables (ActivityFeed by date)
Archive old data (posts older than 2 years)

SEO Optimization:
Public Pages (for discoverability):

User profiles: /community/@{username}
Book clubs: /community/clubs/{club-slug}
Public reviews: /community/reviews/{review-id}
Posts: /community/posts/{post-id}

Meta Tags:

Dynamic OG tags for sharing
Twitter cards
Structured data (JSON-LD):

Person schema for profiles
Review schema for reviews
Organization schema for book clubs