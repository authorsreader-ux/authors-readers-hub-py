"""Community service for managing all social features."""

from datetime import datetime, timedelta
from typing import Optional, List, Dict, Any, Tuple
from mongoengine import Q, DoesNotExist, NotUniqueError
from mongoengine.queryset.visitor import Q as MongoQ

from app.models import (
    User, Book, UserProfile, UserFollow, UserBlock,
    Review, ReviewLike, ReviewComment,
    Post, PostLike, PostComment,
    BookClub, BookClubMember, BookClubBook, BookClubDiscussion,
    ReadingChallenge, ChallengeParticipant,
    ActivityFeed, Notification,
    Report
)
from app.utils.exceptions import PermissionError
from app import socketio


class CommunityService:
    """Service for community features including profiles, follows, reviews, posts, clubs, challenges."""

    # ========================
    # QUESTION & ANSWER METHODS
    # ========================

    @staticmethod
    def create_question(
        user_id: str,
        book_id: str,
        title: str,
        content: str,
        community_ids: List[str],
        tags: List[str] | None = None,
    ) -> Dict[str, Any]:
        """Create a new question for a book, visible to selected communities.

        Only authors and subscribed users can create questions.
        """
        from app.models import UserProfile, Question, QuestionCommunity, Book
        from app.models.subscription import Subscription as SubModel

        user_profile = UserProfile.objects(user_id=user_id).first()
        if not user_profile:
            raise PermissionError("User profile not found")

        # Permission: Only authors or subscribed users
        is_author = user_profile.community_role == 'author'
        is_subscribed = bool(SubModel.objects(user_id=user_id, is_active=True).first())
        if not (is_author or is_subscribed):
            raise PermissionError("Only authors or subscribed users can create questions.")

        # Validate book
        book = Book.objects(id=book_id).first()
        if not book:
            raise DoesNotExist("Book not found")

        # Create question
        question = Question(
            user_id=user_id,
            title=title,
            content=content,
            tags=tags or [],
            answers_count=0,
            volunteers_count=0,
            is_open=True,
        )
        question.save()

        # Link to communities
        for cid in community_ids:
            qc = QuestionCommunity(question_id=question.id, community_id=cid)
            qc.save()

        return question.to_dict()

    @staticmethod
    def answer_question(user_id: str, question_id: str, content: str) -> Dict[str, Any]:
        """Answer an existing question. All users can answer."""
        from app.models import Question, Answer

        question = Question.objects(id=question_id, is_open=True).first()
        if not question:
            raise DoesNotExist("Question not found or closed")

        answer = Answer(user_id=user_id, question_id=question_id, content=content)
        answer.save()

        # Increment answer count
        question.answers_count += 1
        question.save()
        return answer.to_dict()

    @staticmethod
    def get_questions_for_book(
        book_id: str | None,
        community_id: str | None = None,
        page: int = 1,
        limit: int = 10,
    ) -> Dict[str, Any]:
        """List questions, optionally filtered by community.

        Note: current implementation filters only by community; the Question
        model does not yet store book_id.
        """
        from app.models import Question, QuestionCommunity

        query = Q()
        if community_id:
            qids = [qc.question_id for qc in QuestionCommunity.objects(community_id=community_id)]
            if qids:
                query &= Q(id__in=qids)
            else:
                return {"questions": [], "page": page, "limit": limit}

        questions = (
            Question.objects(query)
            .order_by("-created_at")
            .skip((page - 1) * limit)
            .limit(limit)
        )

        return {
            "questions": [q.to_dict() for q in questions],
            "page": page,
            "limit": limit,
        }

    @staticmethod
    def get_answers_for_question(question_id: str, page: int = 1, limit: int = 10) -> Dict[str, Any]:
        """List answers for a question."""
        from app.models import Answer

        answers = (
            Answer.objects(question_id=question_id)
            .order_by("-created_at")
            .skip((page - 1) * limit)
            .limit(limit)
        )

        return {
            "answers": [a.to_dict() for a in answers],
            "page": page,
            "limit": limit,
        }

    # ========================
    # USER PROFILE METHODS
    # ========================

    @staticmethod
    def get_user_profile(username_or_id: str, viewer_id: Optional[str] = None) -> Dict[str, Any]:
        """Fetch complete user profile with stats and relationship info."""
        # Find user by username or ID
        try:
            user = (
                User.objects(username=username_or_id).first()
                or User.objects(id=username_or_id).first()
            )
            if not user:
                raise DoesNotExist("User not found")
        except Exception:
            raise DoesNotExist("User not found")

        profile = UserProfile.objects(user_id=user.id).first()
        if not profile:
            raise DoesNotExist("User profile not found")

        # Check privacy settings
        if not profile.is_public and str(user.id) != viewer_id:
            raise PermissionError("This profile is private")

        # Check if viewer is blocked
        if viewer_id:
            is_blocked = UserBlock.objects(
                blocker_id=user.id, blocked_id=viewer_id
            ).first()
            if is_blocked:
                raise PermissionError("You are blocked by this user")

        profile_data = profile.to_dict()
        profile_data["user"] = user.to_dict()

        # Add relationship info for viewer
        if viewer_id:
            is_following = UserFollow.objects(
                follower_id=viewer_id, following_id=user.id
            ).first()
            profile_data["is_following"] = bool(is_following)

            # Check mutual follows
            is_followed_by = UserFollow.objects(
                follower_id=user.id, following_id=viewer_id
            ).first()
            profile_data["is_followed_by"] = bool(is_followed_by)

        return profile_data

    @staticmethod
    def update_user_profile(user_id: str, profile_data: Dict[str, Any]) -> Dict[str, Any]:
        """Update user profile information."""
        profile = UserProfile.objects(user_id=user_id).first()
        if not profile:
            profile = UserProfile(user_id=user_id)

        # Validate and update fields
        if "display_name" in profile_data:
            existing = UserProfile.objects(
                display_name=profile_data["display_name"]
            ).first()
            if existing and str(existing.user_id) != user_id:
                raise ValueError("Display name already taken")
            profile.display_name = profile_data["display_name"]

        if "bio" in profile_data:
            profile.bio = profile_data["bio"][:500]

        if "location" in profile_data:
            profile.location = profile_data["location"]

        if "website" in profile_data:
            profile.website = profile_data["website"]

        if "reading_preferences" in profile_data:
            profile.reading_preferences = profile_data["reading_preferences"]

        if "social_links" in profile_data:
            profile.social_links = profile_data["social_links"]

        if "is_public" in profile_data:
            profile.is_public = profile_data["is_public"]

        profile.save()
        return profile.to_dict()

    @staticmethod
    def upload_avatar(user_id: str, image_url: str) -> Dict[str, Any]:
        """Update user avatar URL."""
        profile = UserProfile.objects(user_id=user_id).first()
        if not profile:
            profile = UserProfile(user_id=user_id)

        profile.avatar_url = image_url
        profile.save()
        return profile.to_dict()

    @staticmethod
    def get_user_badges(user_id: str) -> List[Dict[str, Any]]:
        """Calculate and return earned badges for a user."""
        profile = UserProfile.objects(user_id=user_id).first()
        if not profile:
            return []

        badges: List[Dict[str, Any]] = []

        # Check badge criteria
        if profile.total_books_read >= 10:
            badges.append({"id": "bookworm", "name": "Bookworm", "icon": "📚"})

        if profile.total_reviews >= 50:
            badges.append(
                {
                    "id": "prolific_reviewer",
                    "name": "Prolific Reviewer",
                    "icon": "✍️",
                }
            )

        if profile.total_followers >= 100:
            badges.append(
                {"id": "influencer", "name": "Influencer", "icon": "⭐"}
            )

        if profile.total_followers >= 1000:
            badges.append(
                {"id": "celebrity", "name": "Celebrity", "icon": "👑"}
            )

        # Calculate reading streak
        recent_reads = Review.objects(user_id=user_id).order_by("-created_at")[:30]
        if recent_reads.count() >= 5:
            badges.append(
                {
                    "id": "dedicated_reader",
                    "name": "Dedicated Reader",
                    "icon": "🔥",
                }
            )

        return badges

    # ========================
    # FOLLOW SYSTEM METHODS
    # ========================

    @staticmethod
    def follow_user(follower_id: str, following_id: str) -> Dict[str, str]:
        """Follow a user.
        
        Args:
            follower_id: User doing the following
            following_id: User being followed
            
        Returns:
            Success message
            
        Raises:
            ValueError: If invalid follow request
        """
        if follower_id == following_id:
            raise ValueError("Cannot follow yourself")
        
        # Check if already following
        existing = UserFollow.objects(follower_id=follower_id, following_id=following_id).first()
        if existing:
            raise ValueError("Already following this user")
        
        # Create follow relationship
        follow = UserFollow(follower_id=follower_id, following_id=following_id)
        follow.save()
        
        # Update counts
        follower_profile = UserProfile.objects(user_id=follower_id).first()
        if follower_profile:
            follower_profile.total_following += 1
            follower_profile.save()
        
        following_profile = UserProfile.objects(user_id=following_id).first()
        if following_profile:
            following_profile.total_followers += 1
            following_profile.save()
        
        # Create notification
        CommunityService.create_notification(
            following_id, follower_id, 'new_follower',
            content=f"New follower!",
            action_url=f"/community/@{User.objects(id=follower_id).first().username}"
        )
        
        # Create activity
        CommunityService.create_activity(
            follower_id, 'followed_user', 'User', following_id
        )
        
        return {'status': 'success', 'message': 'User followed'}
    
    @staticmethod
    def unfollow_user(follower_id: str, following_id: str) -> Dict[str, str]:
        """Unfollow a user.
        
        Args:
            follower_id: User doing the unfollowing
            following_id: User being unfollowed
            
        Returns:
            Success message
        """
        follow = UserFollow.objects(follower_id=follower_id, following_id=following_id).first()
        if follow:
            follow.delete()
            
            # Update counts
            follower_profile = UserProfile.objects(user_id=follower_id).first()
            if follower_profile and follower_profile.total_following > 0:
                follower_profile.total_following -= 1
                follower_profile.save()
            
            following_profile = UserProfile.objects(user_id=following_id).first()
            if following_profile and following_profile.total_followers > 0:
                following_profile.total_followers -= 1
                following_profile.save()
        
        return {'status': 'success', 'message': 'User unfollowed'}
    
    @staticmethod
    def get_followers(user_id: str, page: int = 1, limit: int = 20) -> Dict[str, Any]:
        """Get user's followers with pagination.
        
        Args:
            user_id: User ID
            page: Page number
            limit: Items per page
            
        Returns:
            Paginated followers list
        """
        skip = (page - 1) * limit
        
        follows = UserFollow.objects(following_id=user_id).skip(skip).limit(limit)
        total = UserFollow.objects(following_id=user_id).count()
        
        followers = []
        for follow in follows:
            user = User.objects(id=follow.follower_id).first()
            profile = UserProfile.objects(user_id=follow.follower_id).first()
            if user and profile:
                follower_data = profile.to_dict()
                follower_data['user'] = user.to_dict()
                followers.append(follower_data)
        
        return {
            'followers': followers,
            'total': total,
            'page': page,
            'pages': (total + limit - 1) // limit
        }
    
    @staticmethod
    def get_following(user_id: str, page: int = 1, limit: int = 20) -> Dict[str, Any]:
        """Get users that user is following.
        
        Args:
            user_id: User ID
            page: Page number
            limit: Items per page
            
        Returns:
            Paginated following list
        """
        skip = (page - 1) * limit
        
        follows = UserFollow.objects(follower_id=user_id).skip(skip).limit(limit)
        total = UserFollow.objects(follower_id=user_id).count()
        
        following = []
        for follow in follows:
            user = User.objects(id=follow.following_id).first()
            profile = UserProfile.objects(user_id=follow.following_id).first()
            if user and profile:
                following_data = profile.to_dict()
                following_data['user'] = user.to_dict()
                following.append(following_data)
        
        return {
            'following': following,
            'total': total,
            'page': page,
            'pages': (total + limit - 1) // limit
        }
    
    @staticmethod
    def get_follow_suggestions(user_id: str, limit: int = 10) -> List[Dict[str, Any]]:
        """Get suggested users to follow based on common interests.
        
        Args:
            user_id: User ID
            limit: Number of suggestions
            
        Returns:
            List of suggested user profiles
        """
        # Get users that people you follow are also following
        my_follows = UserFollow.objects(follower_id=user_id).values_list('following_id')
        
        suggestions = UserFollow.objects(
            follower_id__in=my_follows,
            following_id__nin=[user_id] + list(my_follows)
        ).values_list('following_id')
        
        suggested_users = []
        for user_id_suggestion in set(suggestions):
            user = User.objects(id=user_id_suggestion).first()
            profile = UserProfile.objects(user_id=user_id_suggestion).first()
            if user and profile:
                suggestion_data = profile.to_dict()
                suggestion_data['user'] = user.to_dict()
                suggested_users.append(suggestion_data)
                if len(suggested_users) >= limit:
                    break
        
        return suggested_users
    
    # ========================
    # REVIEW METHODS
    # ========================
    
    @staticmethod
    def create_review(user_id: str, book_id: str, review_data: Dict[str, Any]) -> Dict[str, Any]:
        """Create or update a review.
        
        Args:
            user_id: Review author
            book_id: Book being reviewed
            review_data: Review content and metadata
            
        Returns:
            Created/updated review data
        """
        # Check for existing review (update instead)
        existing = Review.objects(user_id=user_id, book_id=book_id).first()
        
        if existing:
            existing.rating = review_data.get('rating', existing.rating)
            existing.title = review_data.get('title', existing.title)
            existing.content = review_data.get('content', existing.content)
            existing.spoiler_warning = review_data.get('spoiler_warning', existing.spoiler_warning)
            existing.reading_status = review_data.get('reading_status', existing.reading_status)
            existing.save()
            review = existing
        else:
            review = Review(
                user_id=user_id,
                book_id=book_id,
                rating=review_data.get('rating'),
                title=review_data.get('title'),
                content=review_data.get('content'),
                spoiler_warning=review_data.get('spoiler_warning', False),
                reading_status=review_data.get('reading_status', 'completed')
            )
            review.save()
        
        # Update user profile review count
        profile = UserProfile.objects(user_id=user_id).first()
        if profile:
            profile.total_reviews = Review.objects(user_id=user_id).count()
            profile.save()
        
        # Add to activity feed
        CommunityService.create_activity(
            user_id, 'reviewed_book', 'Review', str(review.id)
        )
        
        return review.to_dict()
    
    @staticmethod
    def update_review(user_id: str, review_id: str, review_data: Dict[str, Any]) -> Dict[str, Any]:
        """Update a review.
        
        Args:
            user_id: User ID (must be review author)
            review_id: Review to update
            review_data: Fields to update
            
        Returns:
            Updated review data
        """
        review = Review.objects(id=review_id, user_id=user_id).first()
        if not review:
            raise DoesNotExist("Review not found or access denied")
        
        for field in ['rating', 'title', 'content', 'spoiler_warning', 'reading_status']:
            if field in review_data:
                setattr(review, field, review_data[field])
        
        review.save()
        return review.to_dict()
    
    @staticmethod
    def delete_review(user_id: str, review_id: str) -> Dict[str, str]:
        """Delete a review (soft delete).
        
        Args:
            user_id: User ID (must be review author)
            review_id: Review to delete
            
        Returns:
            Success message
        """
        review = Review.objects(id=review_id, user_id=user_id).first()
        if not review:
            raise DoesNotExist("Review not found or access denied")
        
        review.delete()
        
        # Update user profile review count
        profile = UserProfile.objects(user_id=user_id).first()
        if profile:
            profile.total_reviews = Review.objects(user_id=user_id).count()
            profile.save()
        
        return {'status': 'success', 'message': 'Review deleted'}
    
    @staticmethod
    def get_book_reviews(book_id: str, sort_by: str = 'recent', page: int = 1, limit: int = 10) -> Dict[str, Any]:
        """Get reviews for a book with sorting options.
        
        Args:
            book_id: Book ID
            sort_by: Sort criteria ('recent', 'popular', 'highest', 'lowest')
            page: Page number
            limit: Items per page
            
        Returns:
            Paginated reviews
        """
        query = Review.objects(book_id=book_id)
        
        # Apply sorting
        if sort_by == 'popular':
            query = query.order_by('-likes_count')
        elif sort_by == 'highest':
            query = query.order_by('-rating')
        elif sort_by == 'lowest':
            query = query.order_by('rating')
        else:  # 'recent'
            query = query.order_by('-created_at')
        
        skip = (page - 1) * limit
        reviews = query.skip(skip).limit(limit)
        total = query.count()
        
        review_list = []
        for review in reviews:
            review_dict = review.to_dict()
            user = User.objects(id=review.user_id).first()
            profile = UserProfile.objects(user_id=review.user_id).first()
            if user and profile:
                review_dict['author'] = profile.to_dict()
                review_dict['author']['user'] = user.to_dict()
            review_list.append(review_dict)
        
        return {
            'reviews': review_list,
            'total': total,
            'page': page,
            'pages': (total + limit - 1) // limit
        }
    
    @staticmethod
    def get_user_reviews(user_id: str, page: int = 1, limit: int = 10) -> Dict[str, Any]:
        """Get all reviews by a user.
        
        Args:
            user_id: User ID
            page: Page number
            limit: Items per page
            
        Returns:
            Paginated user reviews
        """
        query = Review.objects(user_id=user_id).order_by('-created_at')
        skip = (page - 1) * limit
        reviews = query.skip(skip).limit(limit)
        total = query.count()
        
        review_list = []
        for review in reviews:
            review_dict = review.to_dict()
            book = Book.objects(id=review.book_id).first()
            if book:
                review_dict['book'] = book.to_dict()
            review_list.append(review_dict)
        
        return {
            'reviews': review_list,
            'total': total,
            'page': page,
            'pages': (total + limit - 1) // limit
        }
    
    @staticmethod
    def like_review(user_id: str, review_id: str) -> Dict[str, str]:
        """Like a review.
        
        Args:
            user_id: User ID
            review_id: Review to like
            
        Returns:
            Success message
        """
        review = Review.objects(id=review_id).first()
        if not review:
            raise DoesNotExist("Review not found")
        
        # Check if already liked
        existing = ReviewLike.objects(user_id=user_id, review_id=review_id).first()
        if existing:
            raise ValueError("Already liked this review")
        
        like = ReviewLike(user_id=user_id, review_id=review_id)
        like.save()
        
        review.likes_count += 1
        review.save()
        
        # Create notification
        CommunityService.create_notification(
            str(review.user_id), user_id, 'review_like',
            target_type='Review', target_id=review_id,
            content="Liked your review",
            action_url=f"/community/reviews/{review_id}"
        )
        
        return {'status': 'success', 'message': 'Review liked'}
    
    @staticmethod
    def unlike_review(user_id: str, review_id: str) -> Dict[str, str]:
        """Unlike a review.
        
        Args:
            user_id: User ID
            review_id: Review to unlike
            
        Returns:
            Success message
        """
        like = ReviewLike.objects(user_id=user_id, review_id=review_id).first()
        if like:
            like.delete()
            
            review = Review.objects(id=review_id).first()
            if review and review.likes_count > 0:
                review.likes_count -= 1
                review.save()
        
        return {'status': 'success', 'message': 'Review unliked'}
    
    @staticmethod
    def add_review_comment(user_id: str, review_id: str, content: str, parent_id: Optional[str] = None) -> Dict[str, Any]:
        """Add comment to a review.
        
        Args:
            user_id: Comment author
            review_id: Review being commented on
            content: Comment text
            parent_id: Parent comment ID (for nested replies)
            
        Returns:
            Created comment data
        """
        review = Review.objects(id=review_id).first()
        if not review:
            raise DoesNotExist("Review not found")
        
        comment = ReviewComment(
            user_id=user_id,
            review_id=review_id,
            parent_comment_id=parent_id,
            content=content
        )
        comment.save()
        
        review.comments_count += 1
        review.save()
        
        # Create notification
        CommunityService.create_notification(
            str(review.user_id), user_id, 'review_comment',
            target_type='Review', target_id=review_id,
            content="Commented on your review",
            action_url=f"/community/reviews/{review_id}"
        )
        
        return comment.to_dict()
    
    # ========================
    # POST & DISCUSSION METHODS
    # ========================
    
    @staticmethod
    def create_post(user_id: str, post_data: Dict[str, Any]) -> Dict[str, Any]:
        """Create a community post.
        
        Args:
            user_id: Post author
            post_data: Post content and metadata
            
        Returns:
            Created post data
        """
        post = Post(
            user_id=user_id,
            post_type=post_data.get('post_type', 'text'),
            title=post_data.get('title'),
            content=post_data.get('content'),
            book_id=post_data.get('book_id'),
            images=post_data.get('images', []),
            tags=post_data.get('tags', []),
            visibility=post_data.get('visibility', 'public')
        )
        post.save()
        
        # Add to activity feed
        CommunityService.create_activity(
            user_id, 'created_post', 'Post', str(post.id)
        )
        
        return post.to_dict()
    
    @staticmethod
    def update_post(user_id: str, post_id: str, post_data: Dict[str, Any]) -> Dict[str, Any]:
        """Update a post.
        
        Args:
            user_id: User ID (must be post author)
            post_id: Post to update
            post_data: Fields to update
            
        Returns:
            Updated post data
        """
        post = Post.objects(id=post_id, user_id=user_id).first()
        if not post:
            raise DoesNotExist("Post not found or access denied")
        
        for field in ['content', 'title', 'tags', 'visibility', 'images']:
            if field in post_data:
                setattr(post, field, post_data[field])
        
        post.save()
        return post.to_dict()
    
    @staticmethod
    def delete_post(user_id: str, post_id: str) -> Dict[str, str]:
        """Delete a post (soft delete).
        
        Args:
            user_id: User ID (must be post author)
            post_id: Post to delete
            
        Returns:
            Success message
        """
        post = Post.objects(id=post_id, user_id=user_id).first()
        if not post:
            raise DoesNotExist("Post not found or access denied")
        
        post.delete()
        
        # Delete associated comments
        PostComment.objects(post_id=post_id).delete()
        PostLike.objects(post_id=post_id).delete()
        
        return {'status': 'success', 'message': 'Post deleted'}
    
    @staticmethod
    def get_community_feed(viewer_id: str, feed_type: str = 'following', page: int = 1, limit: int = 20) -> Dict[str, Any]:
        """Get community feed with different feed types.
        
        Args:
            viewer_id: User viewing the feed
            feed_type: Feed type ('following', 'discover', 'trending', 'recent')
            page: Page number
            limit: Items per page
            
        Returns:
            Paginated feed posts
        """
        skip = (page - 1) * limit
        
        if feed_type == 'following':
            # Posts from followed users
            following = UserFollow.objects(follower_id=viewer_id).values_list('following_id')
            query = Post.objects(
                user_id__in=following,
                visibility__in=['public', 'followers']
            ).order_by('-created_at')
        
        elif feed_type == 'trending':
            # Most engagement in last 48 hours
            time_threshold = datetime.utcnow() - timedelta(days=2)
            query = Post.objects(
                created_at__gte=time_threshold,
                visibility='public'
            ).order_by('-likes_count', '-comments_count')
        
        elif feed_type == 'discover':
            # Algorithm-based recommendations (currently random sample)
            query = Post.objects(visibility='public').order_by('-created_at')
        
        else:  # 'recent'
            # Chronological recent posts
            query = Post.objects(visibility='public').order_by('-created_at')
        
        # Check blocked users
        blocked_users = UserBlock.objects(blocker_id=viewer_id).values_list('blocked_id')
        query = query(user_id__nin=blocked_users)
        
        posts = query.skip(skip).limit(limit)
        total = query.count()
        
        post_list = []
        for post in posts:
            post_dict = post.to_dict()
            user = User.objects(id=post.user_id).first()
            profile = UserProfile.objects(user_id=post.user_id).first()
            if user and profile:
                post_dict['author'] = profile.to_dict()
                post_dict['author']['user'] = user.to_dict()
            
            # Check if viewer liked
            liked = PostLike.objects(user_id=viewer_id, post_id=post.id).first()
            post_dict['is_liked'] = bool(liked)
            
            post_list.append(post_dict)
        
        return {
            'posts': post_list,
            'total': total,
            'page': page,
            'pages': (total + limit - 1) // limit
        }
    
    @staticmethod
    def like_post(user_id: str, post_id: str) -> Dict[str, str]:
        """Like a post.
        
        Args:
            user_id: User ID
            post_id: Post to like
            
        Returns:
            Success message
        """
        post = Post.objects(id=post_id).first()
        if not post:
            raise DoesNotExist("Post not found")
        
        existing = PostLike.objects(user_id=user_id, post_id=post_id).first()
        if existing:
            raise ValueError("Already liked this post")
        
        like = PostLike(user_id=user_id, post_id=post_id)
        like.save()
        
        post.likes_count += 1
        post.save()
        
        # Create notification
        CommunityService.create_notification(
            str(post.user_id), user_id, 'post_like',
            target_type='Post', target_id=post_id,
            content="Liked your post",
            action_url=f"/community/posts/{post_id}"
        )
        
        return {'status': 'success', 'message': 'Post liked'}
    
    @staticmethod
    def add_post_comment(user_id: str, post_id: str, content: str, parent_id: Optional[str] = None) -> Dict[str, Any]:
        """Add comment to a post.
        
        Args:
            user_id: Comment author
            post_id: Post being commented on
            content: Comment text
            parent_id: Parent comment ID (for nested replies)
            
        Returns:
            Created comment data
        """
        post = Post.objects(id=post_id).first()
        if not post:
            raise DoesNotExist("Post not found")
        
        comment = PostComment(
            user_id=user_id,
            post_id=post_id,
            parent_comment_id=parent_id,
            content=content
        )
        comment.save()
        
        post.comments_count += 1
        post.save()
        
        # Create notification
        CommunityService.create_notification(
            str(post.user_id), user_id, 'post_comment',
            target_type='Post', target_id=post_id,
            content="Commented on your post",
            action_url=f"/community/posts/{post_id}"
        )
        
        return comment.to_dict()
    
    @staticmethod
    def share_post(user_id: str, post_id: str, share_type: str = 'repost') -> Dict[str, str]:
        """Share/repost a post.
        
        Args:
            user_id: User sharing the post
            post_id: Post to share
            share_type: Type of share ('repost', 'quote')
            
        Returns:
            Success message
        """
        post = Post.objects(id=post_id).first()
        if not post:
            raise DoesNotExist("Post not found")
        
        post.shares_count += 1
        post.save()
        
        # Create notification
        CommunityService.create_notification(
            str(post.user_id), user_id, 'post_comment',
            target_type='Post', target_id=post_id,
            content="Shared your post",
            action_url=f"/community/posts/{post_id}"
        )
        
        return {'status': 'success', 'message': 'Post shared'}
    
    # ========================
    # BOOK CLUB METHODS
    # ========================
    
    @staticmethod
    def create_book_club(user_id: str, club_data: Dict[str, Any]) -> Dict[str, Any]:
        """Create a new book club.
        
        Args:
            user_id: Club creator
            club_data: Club information
            
        Returns:
            Created club data
        """
        club = BookClub(
            creator_id=user_id,
            name=club_data.get('name'),
            description=club_data.get('description'),
            cover_image_url=club_data.get('cover_image_url'),
            privacy=club_data.get('privacy', 'public'),
            member_limit=club_data.get('member_limit'),
            tags=club_data.get('tags', []),
            meeting_schedule=club_data.get('meeting_schedule'),
            rules=club_data.get('rules')
        )
        club.save()
        
        # Add creator as admin member
        member = BookClubMember(
            club_id=club.id,
            user_id=user_id,
            role='admin'
        )
        member.save()
        
        # Create activity
        CommunityService.create_activity(
            user_id, 'joined_club', 'BookClub', str(club.id)
        )
        
        return club.to_dict()
    
    @staticmethod
    def update_book_club(user_id: str, club_id: str, club_data: Dict[str, Any]) -> Dict[str, Any]:
        """Update a book club.
        
        Args:
            user_id: User updating (must be admin/moderator)
            club_id: Club to update
            club_data: Fields to update
            
        Returns:
            Updated club data
        """
        club = BookClub.objects(id=club_id).first()
        if not club:
            raise DoesNotExist("Club not found")
        
        member = BookClubMember.objects(club_id=club_id, user_id=user_id).first()
        if not member or member.role == 'member':
            raise PermissionError("Only admins/moderators can update club")
        
        for field in ['name', 'description', 'cover_image_url', 'privacy', 'tags', 'rules', 'meeting_schedule']:
            if field in club_data:
                setattr(club, field, club_data[field])
        
        club.save()
        return club.to_dict()
    
    @staticmethod
    def join_book_club(user_id: str, club_id: str, invite_code: Optional[str] = None) -> Dict[str, str]:
        """Join a book club.
        
        Args:
            user_id: User joining
            club_id: Club to join
            invite_code: Invite code if private club
            
        Returns:
            Success message
        """
        club = BookClub.objects(id=club_id).first()
        if not club:
            raise DoesNotExist("Club not found")
        
        # Check already member
        existing = BookClubMember.objects(club_id=club_id, user_id=user_id).first()
        if existing:
            raise ValueError("Already a member of this club")
        
        # Check member limit
        if club.member_limit and club.member_count >= club.member_limit:
            raise ValueError("Club is at maximum capacity")
        
        member = BookClubMember(
            club_id=club_id,
            user_id=user_id,
            role='member'
        )
        member.save()
        
        club.member_count += 1
        club.save()
        
        # Create activity
        CommunityService.create_activity(
            user_id, 'joined_club', 'BookClub', club_id
        )
        
        return {'status': 'success', 'message': 'Joined book club'}
    
    @staticmethod
    def leave_book_club(user_id: str, club_id: str) -> Dict[str, str]:
        """Leave a book club.
        
        Args:
            user_id: User leaving
            club_id: Club to leave
            
        Returns:
            Success message
        """
        member = BookClubMember.objects(club_id=club_id, user_id=user_id).first()
        if not member:
            raise DoesNotExist("Not a member of this club")
        
        member.delete()
        
        club = BookClub.objects(id=club_id).first()
        if club and club.member_count > 0:
            club.member_count -= 1
            club.save()
        
        return {'status': 'success', 'message': 'Left book club'}
    
    @staticmethod
    def get_book_clubs(filters: Optional[Dict[str, Any]] = None, page: int = 1, limit: int = 20) -> Dict[str, Any]:
        """Browse book clubs with filtering.
        
        Args:
            filters: Filter criteria
            page: Page number
            limit: Items per page
            
        Returns:
            Paginated clubs list
        """
        query = BookClub.objects(is_active=True)
        
        if filters:
            if filters.get('privacy'):
                query = query(privacy=filters['privacy'])
        
        query = query.order_by('-created_at')
        skip = (page - 1) * limit
        clubs = query.skip(skip).limit(limit)
        total = query.count()
        
        club_list = [club.to_dict() for club in clubs]
        
        return {
            'clubs': club_list,
            'total': total,
            'page': page,
            'pages': (total + limit - 1) // limit
        }
    
    @staticmethod
    def get_club_details(club_id: str, viewer_id: Optional[str] = None) -> Dict[str, Any]:
        """Get complete club details.
        
        Args:
            club_id: Club ID
            viewer_id: User viewing the club
            
        Returns:
            Club details with members and current book
        """
        club = BookClub.objects(id=club_id).first()
        if not club:
            raise DoesNotExist("Club not found")
        
        club_dict = club.to_dict()
        
        # Add members
        members = BookClubMember.objects(club_id=club_id).limit(10)
        club_dict['members'] = [member.to_dict() for member in members]
        
        # Add current book
        if club.current_book_id:
            book = Book.objects(id=club.current_book_id).first()
            if book:
                club_dict['current_book'] = book.to_dict()
        
        # Check if viewer is member
        if viewer_id:
            is_member = BookClubMember.objects(club_id=club_id, user_id=viewer_id).first()
            club_dict['is_member'] = bool(is_member)
        
        return club_dict
    
    @staticmethod
    def set_club_current_book(user_id: str, club_id: str, book_id: str, schedule: Dict[str, Any]) -> Dict[str, str]:
        """Set current book for club.
        
        Args:
            user_id: User making change (admin/moderator)
            club_id: Club ID
            book_id: Book ID
            schedule: Start and end dates
            
        Returns:
            Success message
        """
        club = BookClub.objects(id=club_id).first()
        if not club:
            raise DoesNotExist("Club not found")
        
        member = BookClubMember.objects(club_id=club_id, user_id=user_id).first()
        if not member or member.role == 'member':
            raise PermissionError("Only admins/moderators can set current book")
        
        # Mark previous as completed
        if club.current_book_id:
            prev = BookClubBook.objects(club_id=club_id, book_id=club.current_book_id).first()
            if prev:
                prev.status = 'completed'
                prev.save()
        
        # Create new book club book
        club_book = BookClubBook(
            club_id=club_id,
            book_id=book_id,
            start_date=schedule.get('start_date'),
            end_date=schedule.get('end_date'),
            status='current',
            added_by=user_id
        )
        club_book.save()
        
        club.current_book_id = book_id
        club.book_count += 1
        club.save()
        
        return {'status': 'success', 'message': 'Book set as current'}
    
    @staticmethod
    def create_club_discussion(user_id: str, club_id: str, discussion_data: Dict[str, Any]) -> Dict[str, Any]:
        """Create discussion in book club.
        
        Args:
            user_id: Discussion author
            club_id: Club ID
            discussion_data: Discussion content
            
        Returns:
            Created discussion data
        """
        # Verify membership
        member = BookClubMember.objects(club_id=club_id, user_id=user_id).first()
        if not member:
            raise PermissionError("Must be club member to create discussions")
        
        discussion = BookClubDiscussion(
            club_id=club_id,
            book_id=discussion_data.get('book_id'),
            user_id=user_id,
            title=discussion_data.get('title'),
            content=discussion_data.get('content')
        )
        discussion.save()
        
        return discussion.to_dict()
    
    @staticmethod
    def get_club_discussions(club_id: str, page: int = 1, limit: int = 10) -> Dict[str, Any]:
        """Get club discussions.
        
        Args:
            club_id: Club ID
            page: Page number
            limit: Items per page
            
        Returns:
            Paginated discussions
        """
        # Pinned first, then recent
        query = BookClubDiscussion.objects(club_id=club_id).order_by('-is_pinned', '-created_at')
        skip = (page - 1) * limit
        discussions = query.skip(skip).limit(limit)
        total = query.count()
        
        discussion_list = [d.to_dict() for d in discussions]
        
        return {
            'discussions': discussion_list,
            'total': total,
            'page': page,
            'pages': (total + limit - 1) // limit
        }
    
    # ========================
    # READING CHALLENGE METHODS
    # ========================
    
    @staticmethod
    def create_reading_challenge(user_id: str, challenge_data: Dict[str, Any]) -> Dict[str, Any]:
        """Create a reading challenge.
        
        Args:
            user_id: Challenge creator
            challenge_data: Challenge details
            
        Returns:
            Created challenge data
        """
        challenge = ReadingChallenge(
            title=challenge_data.get('title'),
            description=challenge_data.get('description'),
            challenge_type=challenge_data.get('challenge_type'),
            target_value=challenge_data.get('target_value'),
            start_date=challenge_data.get('start_date'),
            end_date=challenge_data.get('end_date'),
            created_by=user_id,
            is_official=challenge_data.get('is_official', False),
            tags=challenge_data.get('tags', [])
        )
        challenge.save()
        
        # Auto-join creator
        participant = ChallengeParticipant(
            challenge_id=challenge.id,
            user_id=user_id
        )
        participant.save()
        
        challenge.participant_count = 1
        challenge.save()
        
        return challenge.to_dict()
    
    @staticmethod
    def join_challenge(user_id: str, challenge_id: str) -> Dict[str, str]:
        """Join a reading challenge.
        
        Args:
            user_id: User joining
            challenge_id: Challenge to join
            
        Returns:
            Success message
        """
        challenge = ReadingChallenge.objects(id=challenge_id).first()
        if not challenge:
            raise DoesNotExist("Challenge not found")
        
        existing = ChallengeParticipant.objects(challenge_id=challenge_id, user_id=user_id).first()
        if existing:
            raise ValueError("Already participating in this challenge")
        
        participant = ChallengeParticipant(
            challenge_id=challenge_id,
            user_id=user_id
        )
        participant.save()
        
        challenge.participant_count += 1
        challenge.save()
        
        # Create activity
        CommunityService.create_activity(
            user_id, 'completed_challenge', 'ReadingChallenge', challenge_id
        )
        
        return {'status': 'success', 'message': 'Joined challenge'}
    
    @staticmethod
    def update_challenge_progress(user_id: str, challenge_id: str, book_id: str) -> Dict[str, Any]:
        """Update challenge progress.
        
        Args:
            user_id: User updating progress
            challenge_id: Challenge ID
            book_id: Book being counted toward challenge
            
        Returns:
            Updated participant data
        """
        challenge = ReadingChallenge.objects(id=challenge_id).first()
        if not challenge:
            raise DoesNotExist("Challenge not found")
        
        participant = ChallengeParticipant.objects(challenge_id=challenge_id, user_id=user_id).first()
        if not participant:
            raise DoesNotExist("Not participating in this challenge")
        
        # Update progress based on challenge type
        if challenge.challenge_type == 'book_count':
            participant.current_progress += 1
        elif challenge.challenge_type == 'page_count':
            book = Book.objects(id=book_id).first()
            if book:
                participant.current_progress += book.pages or 0
        
        # Check if completed
        if participant.current_progress >= challenge.target_value:
            participant.is_completed = True
            participant.completed_at = datetime.utcnow()
            
            # Award badge
            CommunityService.create_activity(
                user_id, 'completed_challenge', 'ReadingChallenge', challenge_id
            )
        
        participant.save()
        
        return participant.to_dict()
    
    @staticmethod
    def get_active_challenges(filters: Optional[Dict[str, Any]] = None, page: int = 1, limit: int = 20) -> Dict[str, Any]:
        """Get active reading challenges.
        
        Args:
            filters: Filter criteria
            page: Page number
            limit: Items per page
            
        Returns:
            Paginated challenges
        """
        now = datetime.utcnow().date()
        query = ReadingChallenge.objects(start_date__lte=now, end_date__gte=now)
        
        if filters:
            if filters.get('is_official') is not None:
                query = query(is_official=filters['is_official'])
        
        query = query.order_by('-participant_count')
        skip = (page - 1) * limit
        challenges = query.skip(skip).limit(limit)
        total = query.count()
        
        challenge_list = [c.to_dict() for c in challenges]
        
        return {
            'challenges': challenge_list,
            'total': total,
            'page': page,
            'pages': (total + limit - 1) // limit
        }
    
    @staticmethod
    def get_challenge_leaderboard(challenge_id: str, page: int = 1, limit: int = 20) -> Dict[str, Any]:
        """Get challenge leaderboard.
        
        Args:
            challenge_id: Challenge ID
            page: Page number
            limit: Items per page
            
        Returns:
            Paginated leaderboard
        """
        query = ChallengeParticipant.objects(challenge_id=challenge_id).order_by('-current_progress')
        skip = (page - 1) * limit
        participants = query.skip(skip).limit(limit)
        total = query.count()
        
        leaderboard = []
        for idx, participant in enumerate(participants, start=skip + 1):
            entry = participant.to_dict()
            user = User.objects(id=participant.user_id).first()
            profile = UserProfile.objects(user_id=participant.user_id).first()
            if user and profile:
                entry['user'] = profile.to_dict()
            entry['rank'] = idx
            leaderboard.append(entry)
        
        return {
            'leaderboard': leaderboard,
            'total': total,
            'page': page,
            'pages': (total + limit - 1) // limit
        }
    
    # ========================
    # ACTIVITY & NOTIFICATION METHODS
    # ========================
    
    @staticmethod
    def create_activity(user_id: str, activity_type: str, target_type: str, target_id: str, metadata: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Create activity feed entry.
        
        Args:
            user_id: User performing action
            activity_type: Type of activity
            target_type: Type of target object
            target_id: ID of target object
            metadata: Additional context
            
        Returns:
            Created activity data
        """
        activity = ActivityFeed(
            user_id=user_id,
            activity_type=activity_type,
            target_type=target_type,
            target_id=str(target_id),
            metadata=metadata or {}
        )
        activity.save()
        return activity.to_dict()
    
    @staticmethod
    def get_user_activity_feed(user_id: str, viewer_id: Optional[str] = None, page: int = 1, limit: int = 20) -> Dict[str, Any]:
        """Get user's public activity feed.
        
        Args:
            user_id: User whose activity to fetch
            viewer_id: User viewing the activity
            page: Page number
            limit: Items per page
            
        Returns:
            Paginated activities
        """
        query = ActivityFeed.objects(user_id=user_id, is_public=True).order_by('-created_at')
        skip = (page - 1) * limit
        activities = query.skip(skip).limit(limit)
        total = query.count()
        
        activity_list = [a.to_dict() for a in activities]
        
        return {
            'activities': activity_list,
            'total': total,
            'page': page,
            'pages': (total + limit - 1) // limit
        }
    
    @staticmethod
    def create_notification(user_id: str, actor_id: str, notification_type: str, 
                          target_type: Optional[str] = None, target_id: Optional[str] = None,
                          content: Optional[str] = None, action_url: Optional[str] = None) -> Dict[str, Any]:
        """Create notification for user.
        
        Args:
            user_id: Recipient user ID
            actor_id: User who triggered notification
            notification_type: Type of notification
            target_type: Type of target object
            target_id: ID of target object
            content: Notification message
            action_url: Deep link to relevant content
            
        Returns:
            Created notification data
        """
        notification = Notification(
            user_id=user_id,
            actor_id=actor_id,
            notification_type=notification_type,
            target_type=target_type,
            target_id=str(target_id) if target_id else None,
            content=content,
            action_url=action_url
        )
        notification.save()
        notif = notification.to_dict()
        # Emit real-time event to recipient's room if SocketIO available
        try:
            room = f'user_{user_id}'
            socketio.emit('notification', notif, to=room)
        except Exception:
            pass
        return notif
    
    @staticmethod
    def get_notifications(user_id: str, filter_type: str = 'all', page: int = 1, limit: int = 20) -> Dict[str, Any]:
        """Get user notifications.
        
        Args:
            user_id: User ID
            filter_type: Filter ('all', 'unread', 'mentions')
            page: Page number
            limit: Items per page
            
        Returns:
            Paginated notifications
        """
        query = Notification.objects(user_id=user_id)
        
        if filter_type == 'unread':
            query = query(is_read=False)
        elif filter_type == 'mentions':
            query = query(notification_type='mention')
        
        query = query.order_by('-created_at')
        skip = (page - 1) * limit
        notifications = query.skip(skip).limit(limit)
        total = query.count()
        
        notification_list = []
        for notif in notifications:
            notif_dict = notif.to_dict()
            if notif.actor_id:
                actor = User.objects(id=notif.actor_id).first()
                profile = UserProfile.objects(user_id=notif.actor_id).first()
                if actor and profile:
                    notif_dict['actor'] = profile.to_dict()
            notification_list.append(notif_dict)
        
        return {
            'notifications': notification_list,
            'total': total,
            'page': page,
            'pages': (total + limit - 1) // limit
        }
    
    @staticmethod
    def mark_notification_read(user_id: str, notification_id: str) -> Dict[str, str]:
        """Mark notification as read.
        
        Args:
            user_id: User ID
            notification_id: Notification to mark
            
        Returns:
            Success message
        """
        notification = Notification.objects(id=notification_id, user_id=user_id).first()
        if not notification:
            raise DoesNotExist("Notification not found")
        
        notification.is_read = True
        notification.save()
        
        return {'status': 'success', 'message': 'Notification marked as read'}
    
    @staticmethod
    def mark_all_read(user_id: str) -> Dict[str, str]:
        """Mark all notifications as read.
        
        Args:
            user_id: User ID
            
        Returns:
            Success message with count
        """
        count = Notification.objects(user_id=user_id, is_read=False).update(is_read=True)
        return {'status': 'success', 'message': f'Marked {count} notifications as read'}
    
    @staticmethod
    def get_unread_count(user_id: str) -> Dict[str, int]:
        """Get unread notification count.
        
        Args:
            user_id: User ID
            
        Returns:
            Unread count
        """
        count = Notification.objects(user_id=user_id, is_read=False).count()
        return {'unread_count': count}
    
    # ========================
    # MODERATION METHODS
    # ========================
    
    @staticmethod
    def block_user(blocker_id: str, blocked_id: str, reason: Optional[str] = None) -> Dict[str, str]:
        """Block a user.
        
        Args:
            blocker_id: User doing blocking
            blocked_id: User being blocked
            reason: Optional reason
            
        Returns:
            Success message
        """
        existing = UserBlock.objects(blocker_id=blocker_id, blocked_id=blocked_id).first()
        if existing:
            raise ValueError("User already blocked")
        
        block = UserBlock(
            blocker_id=blocker_id,
            blocked_id=blocked_id,
            reason=reason
        )
        block.save()
        
        # Remove follow relationships
        UserFollow.objects(follower_id=blocker_id, following_id=blocked_id).delete()
        UserFollow.objects(follower_id=blocked_id, following_id=blocker_id).delete()
        
        return {'status': 'success', 'message': 'User blocked'}
    
    @staticmethod
    def unblock_user(blocker_id: str, blocked_id: str) -> Dict[str, str]:
        """Unblock a user.
        
        Args:
            blocker_id: User who blocked
            blocked_id: User to unblock
            
        Returns:
            Success message
        """
        block = UserBlock.objects(blocker_id=blocker_id, blocked_id=blocked_id).first()
        if block:
            block.delete()
        
        return {'status': 'success', 'message': 'User unblocked'}
    
    @staticmethod
    def report_content(reporter_id: str, report_data: Dict[str, Any]) -> Dict[str, str]:
        """Report inappropriate content.
        
        Args:
            reporter_id: User reporting
            report_data: Report details
            
        Returns:
            Success message
        """
        report = Report(
            reporter_id=reporter_id,
            reported_user_id=report_data.get('reported_user_id'),
            target_type=report_data.get('target_type'),
            target_id=report_data.get('target_id'),
            reason=report_data.get('reason'),
            description=report_data.get('description')
        )
        report.save()
        
        return {'status': 'success', 'message': 'Report submitted', 'report_id': str(report.id)}
    
    @staticmethod
    def review_report(moderator_id: str, report_id: str, action: str, notes: Optional[str] = None) -> Dict[str, str]:
        """Review and action a report.
        
        Args:
            moderator_id: Moderator user ID
            report_id: Report to review
            action: Action to take ('warn', 'suspend', 'delete', 'dismiss')
            notes: Optional moderator notes
            
        Returns:
            Success message
        """
        report = Report.objects(id=report_id).first()
        if not report:
            raise DoesNotExist("Report not found")
        
        report.reviewed_by = moderator_id
        report.reviewed_at = datetime.utcnow()
        
        if action == 'delete':
            report.status = 'actioned'
            # Delete the reported content based on target_type
            if report.target_type == 'Review':
                Review.objects(id=report.target_id).delete()
            elif report.target_type == 'Post':
                Post.objects(id=report.target_id).delete()
            elif report.target_type == 'Comment':
                PostComment.objects(id=report.target_id).delete()
        elif action == 'dismiss':
            report.status = 'dismissed'
        else:
            report.status = 'reviewed'
        
        report.save()
        
        return {'status': 'success', 'message': f'Report {action}ed'}
