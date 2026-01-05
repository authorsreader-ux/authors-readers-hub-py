# Authentication & Role-Based Access Control

## Overview

The Authors Hub now features a complete Google-like authentication system with three user roles, each with distinct permissions and capabilities.

---

## User Roles & Permissions

### 1. **Free User** 👤
**Characteristics**: No subscription required, free to join

**Permissions**:
- ✅ Answer questions on Q&A page
- ✅ Comment on community posts
- ✅ Browse all communities
- ✅ View author profiles
- ✅ Read book reviews

**Restrictions**:
- ❌ Cannot create community posts
- ❌ Cannot ask questions
- ❌ Cannot advertise books
- ❌ Cannot volunteer as reviewer

**Database**: 
- `user_role`: "free"
- `subscription_tier`: "free"

---

### 2. **Subscriber** ⭐
**Characteristics**: Paid subscription tier, enhanced capabilities

**Permissions**:
- ✅ All Free User permissions
- ✅ Create posts in communities
- ✅ Create Q&A questions
- ✅ Answer questions on Q&A
- ✅ Volunteer as book reviewer
- ✅ Access premium communities
- ✅ Get priority support

**Restrictions**:
- ❌ Cannot upload writings
- ❌ Cannot advertise books
- ❌ Not verified as author

**Database**:
- `user_role`: "subscriber"
- `subscription_tier`: "premium"

---

### 3. **Verified Author** ✍️
**Characteristics**: Verified author status with highest capabilities

**Permissions**:
- ✅ All Subscriber permissions
- ✅ Upload own writings
- ✅ Create advertise book campaigns
- ✅ Direct reader communication
- ✅ Exclusive author dashboard
- ✅ Author-only communities
- ✅ Advanced analytics

**Restrictions**:
- ❌ None

**Database**:
- `user_role`: "author"
- `is_verified_author`: True
- `subscription_tier`: "premium" (automatic)

---

## Registration Flow

### Sign Up Page: `/signup`

**Step 1: User Type Selection**
Users select one of three options:
- 👤 Free User - Browse & Comment
- ⭐ Subscriber - Create & Review
- ✍️ Author - Verified Author

**Step 2: Role-Based Benefits Display**
Dynamic benefits list showing what's included in each role

**Step 3: Account Information**
- Email address
- Username (unique)
- First name
- Last name
- Password (8+ characters)
- Confirm password

**Step 4: Author Verification (if Author selected)**
- Requires author verification code
- Contact admin for code
- Verification code: `AUTHOR_VERIFIED_2026`

**Step 5: Submission**
```javascript
POST /api/v1/auth/register

Request:
{
  "email": "user@example.com",
  "username": "username",
  "first_name": "First",
  "last_name": "Last",
  "password": "SecurePass123",
  "user_role": "free|subscriber|author",
  "author_code": "AUTHOR_VERIFIED_2026"  // Only if author
}

Response:
{
  "message": "User registered successfully",
  "user": { ... },
  "user_role": "free|subscriber|author",
  "access_token": "jwt_token",
  "refresh_token": "jwt_token"
}
```

---

## Login Flow

### Sign In Page: `/login`

**Step 1: Credentials**
- Email/Username
- Password
- Remember me (optional)

**Step 2: Authentication**
```javascript
POST /api/v1/auth/login

Request:
{
  "email": "user@example.com or username",
  "password": "SecurePass123",
  "remember_me": true
}

Response:
{
  "message": "Login successful",
  "user": { ... },
  "user_role": "free|subscriber|author",
  "access_token": "jwt_token",
  "refresh_token": "jwt_token"
}
```

**Step 3: Token Storage**
- `access_token` → localStorage
- `user_role` → localStorage
- Redirect to `/communities`

---

## Demo Credentials

For testing purposes, use these credentials:

### Free User
```
Email: demo@free.com
Password: Demo@1234
Role: Free User
```

### Subscriber
```
Email: demo@subscriber.com
Password: Demo@1234
Role: Subscriber
```

### Verified Author
```
Email: demo@author.com
Password: Demo@1234
Role: Verified Author
Code: AUTHOR_VERIFIED_2026
```

---

## Access Control Implementation

### Frontend Protection

**1. Role Check Helper**
```javascript
function getUserRole() {
    return localStorage.getItem('user_role');
}

function hasRole(requiredRole) {
    const userRole = getUserRole();
    const roles = {
        'free': 1,
        'subscriber': 2,
        'author': 3
    };
    return roles[userRole] >= roles[requiredRole];
}
```

**2. Conditional UI Rendering**
```javascript
// Show "Create Post" button only for subscribers and authors
if (hasRole('subscriber')) {
    showCreatePostButton();
}

// Show "Upload Writing" only for authors
if (hasRole('author')) {
    showUploadWritingOption();
}
```

### Backend Protection

**1. JWT Authentication**
```python
@auth_bp.route("/protected")
@jwt_required()
def protected():
    user_id = get_jwt_identity()
    user = User.objects(id=user_id).first()
    return jsonify({"user": user.to_dict()})
```

**2. Role-Based Authorization**
```python
def require_role(required_role):
    def decorator(f):
        @wraps(f)
        @jwt_required()
        def decorated_function(*args, **kwargs):
            user_id = get_jwt_identity()
            user = User.objects(id=user_id).first()
            
            if not user:
                return jsonify({"error": "User not found"}), 404
            
            role_hierarchy = {'free': 1, 'subscriber': 2, 'author': 3}
            if role_hierarchy.get(user.user_role, 0) < role_hierarchy.get(required_role, 0):
                return jsonify({"error": "Insufficient permissions"}), 403
            
            return f(*args, **kwargs)
        return decorated_function
    return decorator

# Usage
@community_bp.route("/posts", methods=["POST"])
@require_role('subscriber')
def create_post():
    # Only subscribers and authors can reach here
    pass
```

---

## Pages & Features by Role

### Communities Page

| Feature | Free | Subscriber | Author |
|---------|------|------------|--------|
| Browse posts | ✅ | ✅ | ✅ |
| Comment on posts | ✅ | ✅ | ✅ |
| Create posts | ❌ | ✅ | ✅ |
| Pin posts | ❌ | ❌ | ✅ |
| Delete own posts | ❌ | ✅ | ✅ |
| Moderate community | ❌ | ❌ | ✅* |

### Q&A Page

| Feature | Free | Subscriber | Author |
|---------|------|------------|--------|
| Browse questions | ✅ | ✅ | ✅ |
| Answer questions | ✅ | ✅ | ✅ |
| Ask questions | ❌ | ✅ | ✅ |
| Mark as best answer | ❌ | ✅* | ✅ |
| Award bounty | ❌ | ❌ | ✅ |

### Reviews Page

| Feature | Free | Subscriber | Author |
|---------|------|------------|--------|
| View reviews | ✅ | ✅ | ✅ |
| Write reviews | ❌ | ✅ | ✅ |
| Volunteer reviewer | ❌ | ✅ | ✅ |
| Get paid review | ❌ | ❌ | ✅ |

### Authors Page

| Feature | Free | Subscriber | Author |
|---------|------|------------|--------|
| Browse authors | ✅ | ✅ | ✅ |
| Follow author | ✅ | ✅ | ✅ |
| Message author | ❌ | ✅ | ✅ |
| Upload writings | ❌ | ❌ | ✅ |
| Create author profile | ❌ | ❌ | ✅ |

*Owner/Moderator only

---

## Database Schema Updates

### User Model
```python
class User(BaseDocument):
    # ... existing fields ...
    is_verified_author = BooleanField(default=False)
    user_role = StringField(default="free", max_length=20)
    # Possible values: "free", "subscriber", "author"
```

### Subscription Model
```python
# Automatically set based on user_role:
# - Free User → FREE tier
# - Subscriber → PREMIUM tier
# - Author → PREMIUM tier
```

---

## API Endpoints for Auth

### Register User
```
POST /api/v1/auth/register
Content-Type: application/json

{
  "email": "user@example.com",
  "username": "username",
  "first_name": "John",
  "last_name": "Doe",
  "password": "SecurePass123",
  "user_role": "free|subscriber|author",
  "author_code": "AUTHOR_VERIFIED_2026"
}
```

### Login User
```
POST /api/v1/auth/login
Content-Type: application/json

{
  "email": "user@example.com",
  "password": "SecurePass123",
  "remember_me": true
}
```

### Refresh Token
```
POST /api/v1/auth/refresh
Authorization: Bearer <refresh_token>
```

---

## Session Management

### Token Storage
- **Access Token**: Stored in localStorage, used for API requests
- **Refresh Token**: Stored securely, used to refresh expired access tokens
- **User Role**: Stored in localStorage for quick UI updates

### Token Expiry
- Access Token: 24 hours
- Refresh Token: 30 days
- Remember Me: 90 days

### Logout
```javascript
function logout() {
    localStorage.removeItem('token');
    localStorage.removeItem('user_role');
    localStorage.removeItem('rememberMe');
    window.location.href = '/login';
}
```

---

## Security Measures

✅ **Password Hashing**: Bcrypt with salt
✅ **JWT Tokens**: Secure token-based authentication
✅ **HTTPS**: Use in production
✅ **CORS**: Configured for security
✅ **Input Validation**: Server-side validation
✅ **Rate Limiting**: Coming soon
✅ **2FA Support**: Coming soon

---

## Pages & URLs

| Page | URL | Auth Required | Roles |
|------|-----|---------------|-------|
| Home/Landing | `/` | No | Public |
| Sign Up | `/signup` | No | Public |
| Login | `/login` | No | Public |
| Communities | `/communities` | Yes | All |
| Q&A | `/qa-feed` | Yes | All |
| Reviews | `/reviews-feed` | Yes | All |
| Authors | `/authors` | Yes | All |
| Dashboard | `/dashboard` | Yes | All |

---

## Testing Checklist

- [ ] Free user can only answer questions
- [ ] Subscriber can create posts
- [ ] Author can upload writings
- [ ] Invalid credentials reject login
- [ ] Author code validation works
- [ ] Tokens refresh properly
- [ ] Logout clears localStorage
- [ ] Role-based UI elements show/hide correctly
- [ ] Protected endpoints require JWT
- [ ] Role hierarchy enforced

---

## Next Steps

1. **Create Permissioned Endpoints**: Update all API routes with `@require_role` decorators
2. **Implement Frontend Guards**: Add role checks in JS before showing UI
3. **Add Admin Panel**: Manage users and verify authors
4. **Implement Subscription Payments**: Stripe integration for subscribers
5. **Add 2FA**: Two-factor authentication for security
6. **Create User Dashboard**: Personal profile and settings page
