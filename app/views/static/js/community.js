/**
 * Community Features JavaScript
 * Handles interactions for community feed, posts, profiles, and real-time updates
 */

// API Configuration
const API_BASE_URL = '/api/v1/community';

/**
 * Community Feed Handler
 */
class CommunityFeedManager {
    constructor() {
        this.currentPage = 1;
        this.feedType = 'following';
        this.isLoading = false;
        this.hasMore = true;
        this.init();
    }

    init() {
        this.setupEventListeners();
        this.loadFeed();
    }

    setupEventListeners() {
        // Tab switching
        document.querySelectorAll('[data-feed-tab]').forEach(tab => {
            tab.addEventListener('click', (e) => {
                e.preventDefault();
                this.feedType = e.target.dataset.feedTab;
                this.currentPage = 1;
                this.feedContainer.innerHTML = '';
                this.loadFeed();
            });
        });

        // Load more button
        const loadMoreBtn = document.querySelector('[data-load-more]');
        if (loadMoreBtn) {
            loadMoreBtn.addEventListener('click', () => this.loadFeed());
        }

        // Infinite scroll
        window.addEventListener('scroll', () => {
            if ((window.innerHeight + window.scrollY) >= document.body.offsetHeight - 500) {
                if (!this.isLoading && this.hasMore) {
                    this.loadFeed();
                }
            }
        });

        // Post creation
        const postBtn = document.querySelector('[data-create-post]');
        if (postBtn) {
            postBtn.addEventListener('click', () => this.showPostModal());
        }

        // Like/comment handlers will be delegated
        this.setupDelegatedListeners();
    }

    setupDelegatedListeners() {
        document.addEventListener('click', (e) => {
            if (e.target.matches('[data-like-post]')) {
                this.likePost(e.target.dataset.postId);
            }
            if (e.target.matches('[data-comment-post]')) {
                this.showCommentModal(e.target.dataset.postId);
            }
            if (e.target.matches('[data-share-post]')) {
                this.sharePost(e.target.dataset.postId);
            }
        });
    }

    async loadFeed() {
        if (this.isLoading || !this.hasMore) return;

        this.isLoading = true;
        try {
            const response = await fetch(
                `${API_BASE_URL}/feed?type=${this.feedType}&page=${this.currentPage}&limit=20`,
                {
                    headers: {
                        'Authorization': `Bearer ${localStorage.getItem('access_token')}`
                    }
                }
            );

            if (!response.ok) throw new Error('Failed to load feed');

            const data = await response.json();
            this.renderPosts(data.posts);
            this.currentPage++;
            this.hasMore = this.currentPage <= data.pages;
        } catch (error) {
            console.error('Error loading feed:', error);
            this.showNotification('Failed to load feed', 'error');
        } finally {
            this.isLoading = false;
        }
    }

    renderPosts(posts) {
        const container = document.querySelector('[data-feed-container]');
        if (!container) return;

        posts.forEach(post => {
            const postEl = this.createPostElement(post);
            container.appendChild(postEl);
        });
    }

    createPostElement(post) {
        const div = document.createElement('div');
        div.className = 'bg-white dark:bg-gray-800 rounded-lg shadow p-6 mb-6';
        div.innerHTML = `
            <div class="flex items-start justify-between mb-4">
                <div class="flex space-x-3">
                    <img src="${post.author.avatar_url || 'https://via.placeholder.com/48'}" 
                         alt="Avatar" class="w-12 h-12 rounded-full">
                    <div>
                        <p class="font-semibold text-gray-900 dark:text-white">
                            ${post.author.display_name}
                        </p>
                        <p class="text-sm text-gray-500 dark:text-gray-400">
                            @${post.author.user.username} • ${this.formatDate(post.created_at)}
                        </p>
                    </div>
                </div>
                <button class="text-gray-400 hover:text-gray-600 dark:hover:text-gray-300">
                    <svg class="w-5 h-5" fill="currentColor" viewBox="0 0 20 20">
                        <path d="M10 6a2 2 0 11-4 0 2 2 0 014 0zM10 12a2 2 0 11-4 0 2 2 0 014 0zM10 18a2 2 0 11-4 0 2 2 0 014 0z"/>
                    </svg>
                </button>
            </div>
            
            <p class="text-gray-900 dark:text-white mb-4">${this.escapeHtml(post.content)}</p>
            
            ${post.images && post.images.length > 0 ? `
                <div class="mb-4 rounded-lg overflow-hidden bg-gray-200 dark:bg-gray-700">
                    <img src="${post.images[0]}" alt="Post image" class="w-full h-auto">
                </div>
            ` : ''}
            
            ${post.tags && post.tags.length > 0 ? `
                <div class="flex flex-wrap gap-2 mb-4">
                    ${post.tags.map(tag => `
                        <span class="inline-block bg-blue-100 dark:bg-blue-900 text-blue-800 dark:text-blue-200 px-3 py-1 rounded-full text-sm">
                            #${tag}
                        </span>
                    `).join('')}
                </div>
            ` : ''}
            
            <div class="border-t border-gray-200 dark:border-gray-700 pt-4 flex items-center space-x-6">
                <button class="flex items-center space-x-2 text-gray-500 dark:text-gray-400 hover:text-red-500 dark:hover:text-red-400 transition-colors"
                        data-like-post="${post.id}"
                        data-liked="${post.is_liked ? 'true' : 'false'}">
                    <svg class="w-5 h-5" fill="${post.is_liked ? 'currentColor' : 'none'}" 
                         stroke="currentColor" viewBox="0 0 24 24">
                        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" 
                              d="M4.318 6.318a4.5 4.5 0 000 6.364L12 20.364l7.682-7.682a4.5 4.5 0 00-6.364-6.364L12 7.636l-1.318-1.318a4.5 4.5 0 00-6.364 0z"/>
                    </svg>
                    <span class="text-sm">${post.likes_count}</span>
                </button>
                
                <button class="flex items-center space-x-2 text-gray-500 dark:text-gray-400 hover:text-blue-500 dark:hover:text-blue-400 transition-colors"
                        data-comment-post="${post.id}">
                    <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" 
                              d="M8 12h.01M12 12h.01M16 12h.01M21 12c0 4.418-4.03 8-9 8a9.863 9.863 0 01-4.255-.949L3 20l1.395-3.72C3.512 15.042 3 13.574 3 12c0-4.418 4.03-8 9-8s9 3.582 9 8z"/>
                    </svg>
                    <span class="text-sm">${post.comments_count}</span>
                </button>
                
                <button class="flex items-center space-x-2 text-gray-500 dark:text-gray-400 hover:text-green-500 dark:hover:text-green-400 transition-colors"
                        data-share-post="${post.id}">
                    <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" 
                              d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-4l-4 4m0 0l-4-4m4 4V4"/>
                    </svg>
                    <span class="text-sm">${post.shares_count}</span>
                </button>
            </div>
        `;
        return div;
    }

    async likePost(postId) {
        try {
            const response = await fetch(
                `${API_BASE_URL}/posts/${postId}/like`,
                {
                    method: 'POST',
                    headers: {
                        'Authorization': `Bearer ${localStorage.getItem('access_token')}`
                    }
                }
            );

            if (!response.ok) throw new Error('Failed to like post');

            this.showNotification('Post liked!', 'success');
        } catch (error) {
            console.error('Error liking post:', error);
            this.showNotification('Failed to like post', 'error');
        }
    }

    async sharePost(postId) {
        if (navigator.share) {
            navigator.share({
                title: 'Check out this post',
                url: window.location.origin + `/community/posts/${postId}`
            });
        } else {
            this.showNotification('Shared!', 'success');
        }
    }

    showPostModal() {
        // Implementation for showing post creation modal
        this.showNotification('Post modal would open here', 'info');
    }

    showCommentModal(postId) {
        // Implementation for showing comment modal
        this.showNotification('Comment modal would open here', 'info');
    }

    formatDate(dateString) {
        const date = new Date(dateString);
        const now = new Date();
        const diff = now - date;
        const hours = Math.floor(diff / 3600000);
        const days = Math.floor(diff / 86400000);

        if (hours < 1) return 'just now';
        if (hours < 24) return `${hours}h ago`;
        if (days < 7) return `${days}d ago`;
        
        return date.toLocaleDateString();
    }

    escapeHtml(text) {
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    }

    showNotification(message, type = 'info') {
        const notification = document.createElement('div');
        notification.className = `fixed top-4 right-4 px-6 py-3 rounded-lg shadow-lg text-white z-50 ${
            type === 'success' ? 'bg-green-600' :
            type === 'error' ? 'bg-red-600' :
            'bg-blue-600'
        }`;
        notification.textContent = message;
        document.body.appendChild(notification);

        setTimeout(() => {
            notification.remove();
        }, 3000);
    }
}

/**
 * User Profile Manager
 */
class UserProfileManager {
    constructor(userId) {
        this.userId = userId;
        this.init();
    }

    init() {
        this.setupEventListeners();
    }

    setupEventListeners() {
        const followBtn = document.querySelector('[data-follow-btn]');
        if (followBtn) {
            followBtn.addEventListener('click', () => this.toggleFollow());
        }

        const editBtn = document.querySelector('[data-edit-profile]');
        if (editBtn) {
            editBtn.addEventListener('click', () => this.showEditModal());
        }
    }

    async toggleFollow() {
        try {
            const response = await fetch(
                `${API_BASE_URL}/users/${this.userId}/follow`,
                {
                    method: 'POST',
                    headers: {
                        'Authorization': `Bearer ${localStorage.getItem('access_token')}`
                    }
                }
            );

            if (!response.ok) throw new Error('Failed to follow user');

            location.reload(); // Reload to update button state
        } catch (error) {
            console.error('Error following user:', error);
        }
    }

    showEditModal() {
        console.log('Edit profile modal would open');
    }
}

/**
 * Notifications Manager
 */
class NotificationsManager {
    constructor() {
        this.init();
    }

    init() {
        this.setupEventListeners();
        this.startPolling();
    }

    setupEventListeners() {
        const markAllReadBtn = document.querySelector('[data-mark-all-read]');
        if (markAllReadBtn) {
            markAllReadBtn.addEventListener('click', () => this.markAllAsRead());
        }

        document.addEventListener('click', (e) => {
            if (e.target.matches('[data-mark-read]')) {
                this.markAsRead(e.target.dataset.notificationId);
            }
        });
    }

    async markAsRead(notificationId) {
        try {
            const response = await fetch(
                `${API_BASE_URL}/notifications/${notificationId}/read`,
                {
                    method: 'PUT',
                    headers: {
                        'Authorization': `Bearer ${localStorage.getItem('access_token')}`
                    }
                }
            );

            if (response.ok) {
                // Update UI to show as read
                document.querySelector(`[data-notification="${notificationId}"]`)?.classList.add('opacity-70');
            }
        } catch (error) {
            console.error('Error marking notification as read:', error);
        }
    }

    async markAllAsRead() {
        try {
            const response = await fetch(
                `${API_BASE_URL}/notifications/mark-all-read`,
                {
                    method: 'PUT',
                    headers: {
                        'Authorization': `Bearer ${localStorage.getItem('access_token')}`
                    }
                }
            );

            if (response.ok) {
                location.reload();
            }
        } catch (error) {
            console.error('Error marking all as read:', error);
        }
    }

    startPolling() {
        setInterval(() => this.checkUnreadCount(), 30000); // Check every 30 seconds
    }

    async checkUnreadCount() {
        try {
            const response = await fetch(
                `${API_BASE_URL}/notifications/unread-count`,
                {
                    headers: {
                        'Authorization': `Bearer ${localStorage.getItem('access_token')}`
                    }
                }
            );

            if (!response.ok) return;

            const data = await response.json();
            this.updateBadge(data.unread_count);
        } catch (error) {
            console.error('Error checking unread count:', error);
        }
    }

    updateBadge(count) {
        const badge = document.querySelector('[data-notification-badge]');
        if (badge) {
            badge.textContent = count;
            badge.style.display = count > 0 ? 'block' : 'none';
        }
    }
}

// Initialize managers when DOM is ready
document.addEventListener('DOMContentLoaded', () => {
    // Determine which manager to initialize based on current page
    const pathname = window.location.pathname;

    if (pathname.includes('/community/feed')) {
        window.feedManager = new CommunityFeedManager();
    } else if (pathname.includes('/community/@')) {
        const userId = pathname.split('/').pop();
        window.profileManager = new UserProfileManager(userId);
    } else if (pathname.includes('/notifications')) {
        window.notificationsManager = new NotificationsManager();
    }

    // Always initialize notifications for badge updates
    if (!window.notificationsManager) {
        window.notificationsManager = new NotificationsManager();
    }
});

// Export for testing
if (typeof module !== 'undefined' && module.exports) {
    module.exports = {
        CommunityFeedManager,
        UserProfileManager,
        NotificationsManager
    };
}
