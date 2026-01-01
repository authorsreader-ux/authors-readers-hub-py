"""Reddit-like ecosystem service with communities, Q&A, reviews, and ads."""

from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
from mongoengine import DoesNotExist, ValidationError, Q

from app.models.community import (
    Subreddit, SubredditMember, RedditPost, RedditComment, 
    RedditVote, Advertisement, Question, Answer, Review
)
from app.models.user import User


class RedditService:
    """Service for Reddit-like ecosystem features."""
    
    # ========================
    # SUBREDDIT METHODS
    # ========================
    
    @staticmethod
    def create_subreddit(
        user_id: str,
        name: str,
        display_name: str,
        description: str = "",
        category: str = "general",
        is_private: bool = False
    ) -> Dict[str, Any]:
        """Create a new subreddit.
        
        Args:
            user_id: Creator/owner user ID
            name: Subreddit name (e.g., 'BookRecommendations')
            display_name: Display name
            description: Community description
            category: Community category
            is_private: Whether subreddit is private
            
        Returns:
            Created subreddit data
        """
        # Check if name already exists
        existing = Subreddit.objects(name=name).first()
        if existing:
            raise ValueError(f"Subreddit '{name}' already exists")
        
        subreddit = Subreddit(
            name=name,
            display_name=display_name,
            description=description,
            owner_id=user_id,
            category=category,
            is_private=is_private,
            member_count=1
        )
        subreddit.save()
        
        # Add creator as member
        member = SubredditMember(
            user_id=user_id,
            subreddit_id=subreddit.id,
            role='owner'
        )
        member.save()
        
        return subreddit.to_dict()
    
    @staticmethod
    def get_subreddit(subreddit_id: str) -> Dict[str, Any]:
        """Get subreddit details."""
        subreddit = Subreddit.objects(id=subreddit_id).first()
        if not subreddit:
            raise DoesNotExist("Subreddit not found")
        return subreddit.to_dict()
    
    @staticmethod
    def list_subreddits(
        category: Optional[str] = None,
        sort_by: str = "members",
        page: int = 1,
        limit: int = 20
    ) -> Dict[str, Any]:
        """List subreddits with pagination."""
        query = {}
        if category:
            query['category'] = category
        
        if sort_by == "members":
            sort_field = '-member_count'
        elif sort_by == "recent":
            sort_field = '-created_at'
        else:
            sort_field = '-post_count'
        
        subreddits = Subreddit.objects(**query).order_by(sort_field)
        total = subreddits.count()
        
        skip = (page - 1) * limit
        results = list(subreddits.skip(skip).limit(limit))
        
        return {
            'subreddits': [s.to_dict() for s in results],
            'total': total,
            'page': page,
            'pages': (total + limit - 1) // limit
        }
    
    @staticmethod
    def join_subreddit(user_id: str, subreddit_id: str) -> Dict[str, str]:
        """Join a subreddit."""
        subreddit = Subreddit.objects(id=subreddit_id).first()
        if not subreddit:
            raise DoesNotExist("Subreddit not found")
        
        existing = SubredditMember.objects(
            user_id=user_id,
            subreddit_id=subreddit_id
        ).first()
        
        if existing:
            raise ValueError("Already a member of this subreddit")
        
        member = SubredditMember(
            user_id=user_id,
            subreddit_id=subreddit_id,
            role='member'
        )
        member.save()
        
        subreddit.member_count += 1
        subreddit.save()
        
        return {'message': 'Successfully joined subreddit'}
    
    @staticmethod
    def leave_subreddit(user_id: str, subreddit_id: str) -> Dict[str, str]:
        """Leave a subreddit."""
        member = SubredditMember.objects(
            user_id=user_id,
            subreddit_id=subreddit_id
        ).first()
        
        if not member:
            raise DoesNotExist("Not a member of this subreddit")
        
        # Can't leave if you're the owner
        if member.role == 'owner':
            raise PermissionError("Owner cannot leave their own subreddit")
        
        subreddit = Subreddit.objects(id=subreddit_id).first()
        if subreddit:
            subreddit.member_count = max(0, subreddit.member_count - 1)
            subreddit.save()
        
        member.delete()
        return {'message': 'Successfully left subreddit'}
    
    # ========================
    # REDDIT POST METHODS
    # ========================
    
    @staticmethod
    def create_post(
        user_id: str,
        subreddit_id: str,
        title: str,
        content: str = "",
        post_type: str = "text",
        url: str = "",
        image_url: str = "",
        tags: List[str] = None
    ) -> Dict[str, Any]:
        """Create a Reddit post in a subreddit."""
        subreddit = Subreddit.objects(id=subreddit_id).first()
        if not subreddit:
            raise DoesNotExist("Subreddit not found")
        
        # Check if user is a member
        member = SubredditMember.objects(
            user_id=user_id,
            subreddit_id=subreddit_id
        ).first()
        if not member:
            raise PermissionError("Must be a member to post")
        
        post = RedditPost(
            user_id=user_id,
            subreddit_id=subreddit_id,
            title=title,
            content=content,
            post_type=post_type,
            url=url if post_type == "link" else "",
            image_url=image_url if post_type == "image" else "",
            tags=tags or []
        )
        post.save()
        
        subreddit.post_count += 1
        subreddit.save()
        
        return post.to_dict()
    
    @staticmethod
    def get_post(post_id: str) -> Dict[str, Any]:
        """Get post details with comments."""
        post = RedditPost.objects(id=post_id).first()
        if not post:
            raise DoesNotExist("Post not found")
        
        post_dict = post.to_dict()
        
        # Get top comments
        comments = RedditComment.objects(
            post_id=post_id,
            parent_comment_id__exists=False
        ).order_by('-upvotes').limit(10)
        
        post_dict['comments'] = [c.to_dict() for c in comments]
        return post_dict
    
    @staticmethod
    def list_posts(
        subreddit_id: Optional[str] = None,
        sort_by: str = "new",
        page: int = 1,
        limit: int = 20
    ) -> Dict[str, Any]:
        """List posts from subreddit or all."""
        query = {}
        if subreddit_id:
            query['subreddit_id'] = subreddit_id
        
        if sort_by == "hot":
            # Hot = recent with high engagement
            time_cutoff = datetime.utcnow() - timedelta(days=2)
            sort_field = '-upvotes'
            query['created_at__gte'] = time_cutoff
        elif sort_by == "top":
            sort_field = '-upvotes'
        else:  # new
            sort_field = '-created_at'
        
        posts = RedditPost.objects(**query).order_by(sort_field)
        total = posts.count()
        
        skip = (page - 1) * limit
        results = list(posts.skip(skip).limit(limit))
        
        return {
            'posts': [p.to_dict() for p in results],
            'total': total,
            'page': page,
            'pages': (total + limit - 1) // limit
        }
    
    @staticmethod
    def upvote_post(user_id: str, post_id: str) -> Dict[str, str]:
        """Upvote a post."""
        post = RedditPost.objects(id=post_id).first()
        if not post:
            raise DoesNotExist("Post not found")
        
        # Check existing vote
        existing = RedditVote.objects(
            user_id=user_id,
            target_type='post',
            target_id=post.id
        ).first()
        
        if existing:
            if existing.vote_type == 'upvote':
                raise ValueError("Already upvoted")
            # Remove downvote and add upvote
            post.downvotes -= 1
            existing.vote_type = 'upvote'
            existing.save()
        else:
            # New upvote
            vote = RedditVote(
                user_id=user_id,
                target_type='post',
                target_id=post.id,
                vote_type='upvote'
            )
            vote.save()
        
        post.upvotes += 1
        post.save()
        
        return {'message': 'Post upvoted'}
    
    @staticmethod
    def downvote_post(user_id: str, post_id: str) -> Dict[str, str]:
        """Downvote a post."""
        post = RedditPost.objects(id=post_id).first()
        if not post:
            raise DoesNotExist("Post not found")
        
        existing = RedditVote.objects(
            user_id=user_id,
            target_type='post',
            target_id=post.id
        ).first()
        
        if existing:
            if existing.vote_type == 'downvote':
                raise ValueError("Already downvoted")
            post.upvotes -= 1
            existing.vote_type = 'downvote'
            existing.save()
        else:
            vote = RedditVote(
                user_id=user_id,
                target_type='post',
                target_id=post.id,
                vote_type='downvote'
            )
            vote.save()
        
        post.downvotes += 1
        post.save()
        
        return {'message': 'Post downvoted'}
    
    # ========================
    # REDDIT COMMENT METHODS
    # ========================
    
    @staticmethod
    def add_comment(
        user_id: str,
        post_id: str,
        content: str,
        parent_comment_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Add comment to a post."""
        post = RedditPost.objects(id=post_id).first()
        if not post:
            raise DoesNotExist("Post not found")
        
        if post.is_locked:
            raise PermissionError("Post is locked")
        
        comment = RedditComment(
            user_id=user_id,
            post_id=post_id,
            parent_comment_id=parent_comment_id,
            content=content
        )
        comment.save()
        
        post.comments_count += 1
        post.save()
        
        return comment.to_dict()
    
    @staticmethod
    def upvote_comment(user_id: str, comment_id: str) -> Dict[str, str]:
        """Upvote a comment."""
        comment = RedditComment.objects(id=comment_id).first()
        if not comment:
            raise DoesNotExist("Comment not found")
        
        existing = RedditVote.objects(
            user_id=user_id,
            target_type='comment',
            target_id=comment.id
        ).first()
        
        if existing:
            if existing.vote_type == 'upvote':
                raise ValueError("Already upvoted")
            comment.downvotes -= 1
            existing.vote_type = 'upvote'
            existing.save()
        else:
            vote = RedditVote(
                user_id=user_id,
                target_type='comment',
                target_id=comment.id,
                vote_type='upvote'
            )
            vote.save()
        
        comment.upvotes += 1
        comment.save()
        
        return {'message': 'Comment upvoted'}
    
    # ========================
    # ADVERTISEMENT METHODS
    # ========================
    
    @staticmethod
    def create_ad(
        user_id: str,
        title: str,
        content: str,
        image_url: str,
        target_url: str,
        target_subreddit_ids: List[str],
        start_date,
        end_date,
        category: str = "book",
        budget: float = 0.0
    ) -> Dict[str, Any]:
        """Create an advertisement."""
        ad = Advertisement(
            user_id=user_id,
            title=title,
            content=content,
            image_url=image_url,
            target_url=target_url,
            target_subreddits=target_subreddit_ids,
            start_date=start_date,
            end_date=end_date,
            category=category,
            budget=budget
        )
        ad.save()
        
        return ad.to_dict()
    
    @staticmethod
    def get_active_ads(subreddit_id: Optional[str] = None, limit: int = 3) -> Dict[str, Any]:
        """Get active advertisements."""
        today = datetime.utcnow().date()
        
        query = {
            'is_active': True,
            'start_date__lte': today,
            'end_date__gte': today
        }
        
        if subreddit_id:
            query['target_subreddits'] = subreddit_id
        
        ads = Advertisement.objects(**query).order_by('-created_at').limit(limit)
        
        return {
            'ads': [a.to_dict() for a in ads],
            'count': len(ads)
        }
    
    @staticmethod
    def record_ad_impression(ad_id: str) -> Dict[str, str]:
        """Record an ad impression (view)."""
        ad = Advertisement.objects(id=ad_id).first()
        if not ad:
            raise DoesNotExist("Advertisement not found")
        
        ad.impressions += 1
        ad.save()
        
        return {'message': 'Impression recorded'}
    
    @staticmethod
    def record_ad_click(ad_id: str) -> Dict[str, str]:
        """Record an ad click."""
        ad = Advertisement.objects(id=ad_id).first()
        if not ad:
            raise DoesNotExist("Advertisement not found")
        
        ad.clicks += 1
        ad.impressions += 1  # Click implies impression
        ad.save()
        
        return {'message': 'Click recorded'}
    
    # ========================
    # QUESTIONS IN SUBREDDITS
    # ========================
    
    @staticmethod
    def post_question_to_subreddit(
        user_id: str,
        subreddit_id: str,
        title: str,
        content: str,
        tags: List[str] = None
    ) -> Dict[str, Any]:
        """Post a question in a subreddit."""
        subreddit = Subreddit.objects(id=subreddit_id).first()
        if not subreddit:
            raise DoesNotExist("Subreddit not found")
        
        # Check membership
        member = SubredditMember.objects(
            user_id=user_id,
            subreddit_id=subreddit_id
        ).first()
        if not member:
            raise PermissionError("Must be a member to post")
        
        question = Question(
            user_id=user_id,
            title=title,
            content=content,
            tags=tags or []
        )
        question.save()
        
        # Create a post that links to the question
        post = RedditPost(
            user_id=user_id,
            subreddit_id=subreddit_id,
            title=f"Q: {title}",
            content=content,
            post_type='text',
            tags=tags or []
        )
        post.save()
        
        subreddit.post_count += 1
        subreddit.save()
        
        return {
            'question': question.to_dict(),
            'post': post.to_dict()
        }
    
    # ========================
    # REVIEWS IN SUBREDDITS
    # ========================
    
    @staticmethod
    def get_subreddit_reviews(
        subreddit_id: Optional[str] = None,
        page: int = 1,
        limit: int = 10
    ) -> Dict[str, Any]:
        """Get reviews visible in a subreddit."""
        # This would filter reviews based on subreddit members' activity
        reviews = Review.objects().order_by('-created_at')
        
        total = reviews.count()
        skip = (page - 1) * limit
        results = list(reviews.skip(skip).limit(limit))
        
        return {
            'reviews': [r.to_dict() for r in results],
            'total': total,
            'page': page,
            'pages': (total + limit - 1) // limit
        }
