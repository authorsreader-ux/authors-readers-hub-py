# Copilot: Create modern responsive base template with the following specifications:

## Base Template Requirements (base.html / layout.html):
- Clean, minimalist design following modern web standards (2024-2025)
- Mobile-first responsive approach using TailwindCSS utility classes
- Semantic HTML5 structure with proper accessibility (ARIA labels, semantic tags)
- Dark mode toggle support with system preference detection
- Smooth transitions and micro-interactions

## Layout Structure:
- Fixed navigation bar with blur effect on scroll (backdrop-filter)
- Responsive hamburger menu for mobile (<768px)
- Main content area with proper max-width container (max-w-7xl)
- Footer with quick links and social media icons
- Toast notification system for user feedback
- Loading state indicators

## Navigation Components:
- Logo/brand on the left
- Search bar (collapsible on mobile)
- User menu dropdown (avatar, profile, settings, logout)
- Subscription status badge
- Cart/library icon with item count badge
- Smooth scroll behavior and active link highlighting

## Design System:
- Color palette: Primary (#3B82F6), Secondary (#8B5CF6), Success (#10B981), Error (#EF4444)
- Typography: Inter/Poppins for headings, system fonts for body
- Spacing: Consistent 4px/8px grid system
- Border radius: rounded-lg (8px) for cards, rounded-full for buttons
- Shadows: Subtle elevation with hover effects
- Breakpoints: sm(640px), md(768px), lg(1024px), xl(1280px), 2xl(1536px)

## Interactive Elements:
- Smooth page transitions with fade effects
- Skeleton loaders for async content
- Animated icons on hover
- Progress indicator for page load
- Breadcrumb navigation for deep pages

## Accessibility Features:
- Skip to main content link
- Keyboard navigation support
- Focus visible states
- Screen reader friendly
- WCAG 2.1 AA compliance

## JavaScript Functionality:
- Dark mode toggle with localStorage persistence
- Mobile menu toggle
- Dropdown menus with click-outside-to-close
- Scroll-to-top button (appears after 300px scroll)
- Auto-hide header on scroll down, show on scroll up

Generate the base template with modern CSS Grid/Flexbox layout, Alpine.js for interactivity, and include CSS custom properties for theming.

# Copilot: Create a modern, conversion-optimized homepage with these specifications:

## Hero Section:
- Full-viewport hero with gradient background (from-blue-600 to-purple-600)
- Compelling headline with animated typing effect or fade-in animation
- Clear CTA buttons: "Start Free Trial" (primary) and "Browse Library" (secondary)
- Hero image/illustration showing eBook reader interface
- Subtle parallax scrolling effect on desktop
- Trust indicators: "10,000+ books", "50K+ readers", "4.8★ rating"

## Features Section:
- 3-column grid (stacks on mobile) showcasing key features
- Icon + Heading + Description format
- Features to highlight:
  * Unlimited Access to vast library
  * Multi-device Sync with cloud progress
  * Offline Reading capability
  * Personalized Recommendations
  * No Ads experience
  * HD Quality books
- Hover effects with subtle lift and shadow
- Icons from Lucide/Heroicons

## Subscription Plans Section:
- 3 pricing cards: Free, Premium ($9.99/mo), Enterprise ($19.99/mo)
- Most popular badge on Premium plan
- Feature comparison list with checkmarks/x-marks
- Animated flip on hover
- "Billed annually" toggle with price update
- Clear CTAs on each card

## Featured Books Carousel:
- Horizontal scrollable book covers (6-8 visible)
- Book card with: Cover image, Title, Author, Rating, "Read Now" overlay on hover
- Snap scroll behavior on mobile
- Navigation arrows on desktop
- Smooth scroll animation

## Testimonials Section:
- 2-3 column grid of user reviews
- User avatar, name, rating, quote
- Rotating testimonials with auto-play carousel
- Quote icon styling

## Stats/Social Proof Section:
- Counter animation on scroll into view
- 4 key metrics: Total books, Active readers, Countries, Avg rating
- Large numbers with labels
- Background with subtle pattern or gradient

## CTA Section:
- Bold background with contrasting text
- Final conversion push: "Start Your Reading Journey Today"
- Email signup form or direct signup button
- Money-back guarantee badge

## Design Requirements:
- Smooth scroll behavior throughout page
- Intersection Observer for scroll animations
- Lazy loading for images
- Optimized for Core Web Vitals
- Responsive images with srcset
- CSS animations (fade-in, slide-up) triggered on scroll

Generate HTML with TailwindCSS classes, Alpine.js for interactivity, and include scroll-triggered animations.

# Copilot: Create a responsive eBook library page with advanced filtering:

## Page Layout:
- Sidebar filter panel (collapsible on mobile as modal/drawer)
- Main content area with book grid
- Top bar with search, view toggle (grid/list), sort dropdown

## Sidebar Filters (left side, 280px width on desktop):
- Search input with debounce
- Category checkboxes (Fiction, Non-fiction, Business, etc.)
- Author multi-select dropdown
- Rating filter (star selector, 4+ stars, 3+ stars, etc.)
- Price range slider (for purchase options)
- Publication year range
- Language selector
- "Clear all filters" button
- Active filter tags at top

## Book Grid (main area):
- Responsive grid: 2 cols (mobile), 3 cols (tablet), 4-5 cols (desktop)
- Each book card includes:
  * Cover image with aspect ratio 2:3
  * Title (truncate after 2 lines)
  * Author name
  * Star rating with count (4.5★ 234 reviews)
  * Reading progress bar (if started)
  * "Continue Reading" or "Start Reading" button
  * Bookmark icon (top-right corner)
  * Hover effect: scale(1.03) with shadow
  * Badge for "New", "Trending", "Bestseller"

## View Modes:
- Grid view (default): Cards with cover prominence
- List view: Horizontal layout with more details (description snippet, pages, duration)

## Sort Options:
- Relevance (default)
- Most Popular
- Highest Rated
- Recently Added
- A-Z / Z-A
- Reading Progress

## Pagination/Infinite Scroll:
- Load more button or infinite scroll
- Skeleton loaders while fetching
- "Showing 1-20 of 500 books" indicator
- Jump to top button

## Empty States:
- "No books found" with illustration
- Suggestions to adjust filters
- "Browse recommended" link

## Performance:
- Virtual scrolling for large lists
- Image lazy loading with blur-up placeholder
- Debounced search (300ms)
- Filter state in URL params for sharing

## Responsive Behavior:
- Mobile: Filters in bottom sheet/modal
- Tablet: Collapsible sidebar
- Desktop: Fixed sidebar, scrollable main content

Generate with TailwindCSS, Alpine.js for filter interactions, and include loading states.

# Copilot: Create an immersive, distraction-free eBook reader interface:

## Reader Layout:
- Full-screen reading mode option (toggle)
- Top toolbar (auto-hide on inactivity after 3 seconds)
- Main reading area (centered, optimal line length 65-75 characters)
- Bottom toolbar with progress
- Side panel for table of contents/bookmarks (toggleable)

## Top Toolbar:
- Back button (to library)
- Book title (truncated)
- Font settings button (opens popover)
- Theme toggle (Light/Sepia/Dark/Auto)
- Bookmark button (with filled/outline state)
- More options menu (download, share, report issue)

## Reading Area:
- Smooth page transitions (slide or fade)
- Swipe gestures on mobile/tablet (left=next, right=previous)
- Click zones: left 30% = previous, right 30% = next, center = toggle toolbar
- Text selection for highlighting and notes
- Optimized typography:
  * Line height: 1.6-1.8
  * Font size: 16-18px default (adjustable 12-24px)
  * Max width: 680px
  * Padding: responsive (24px mobile, 48px desktop)

## Font Settings Panel (Popover):
- Font family selector (Serif: Georgia, Merriweather | Sans: Inter, Roboto)
- Font size slider (12px - 24px)
- Line spacing slider (1.2 - 2.0)
- Text alignment (left, justify)
- Margin/padding adjustment
- Live preview of changes

## Theme Options:
- Light mode: #FFFFFF bg, #1F2937 text
- Sepia mode: #F4ECD8 bg, #5B4636 text
- Dark mode: #1F2937 bg, #F9FAFB text
- High contrast mode for accessibility
- Smooth transition between themes (300ms)

## Bottom Toolbar:
- Chapter/page progress bar (seekable)
- Current page / Total pages indicator
- Previous page button
- Next page button
- Reading time estimate (e.g., "5 min left in chapter")
- Chapter dropdown (quick navigation)

## Side Panel (TOC & Bookmarks):
- Tabs: Table of Contents | Bookmarks | Notes
- Collapsible chapter hierarchy
- Click to jump to section
- Bookmark list with page number and timestamp
- Note preview with edit/delete options
- Search within book functionality

## Reading Features:
- Auto-save reading position (every 30 seconds)
- Highlight text with color options (yellow, green, blue, pink)
- Add notes to highlighted text
- Dictionary lookup on word selection
- Text-to-speech button (play/pause)
- Full-screen mode (hides all UI)

## Keyboard Shortcuts:
- Arrow Left/Right: Previous/Next page
- Space: Next page
- F: Full-screen toggle
- T: Theme toggle
- B: Bookmark current page
- ESC: Exit full-screen or close panels

## Mobile Optimizations:
- Touch-friendly targets (min 44x44px)
- Prevent accidental swipe-back
- Pinch to zoom support
- Orientation lock option
- Battery-saving mode (reduce animations)

## Accessibility:
- Screen reader support for navigation
- Focus management for keyboard users
- High contrast mode
- Adjustable text size
- ARIA labels for all interactive elements

## Performance:
- Preload next 2 pages
- Virtual rendering for long books
- Debounced position saving
- Optimized font loading
- Hardware-accelerated animations

Generate with TailwindCSS, Alpine.js/vanilla JS for interactions, localStorage for preferences, and smooth transitions.

# Copilot: Create a personalized user dashboard with analytics and quick access:

## Dashboard Layout:
- Grid-based responsive layout (12-column system)
- Sidebar navigation (collapsible on mobile)
- Main content area with widgets/cards

## Sidebar Navigation:
- User profile card (avatar, name, subscription tier badge)
- Menu items:
  * Dashboard (active)
  * My Library
  * Reading History
  * Bookmarks & Notes
  * Recommendations
  * Account Settings
  * Subscription & Billing
  * Help & Support
- Subscription status indicator with days remaining

## Dashboard Widgets (Cards):

### 1. Reading Statistics Card:
- Books read this month/year
- Total reading time
- Current streak (days)
- Circular progress charts with animations
- Comparison to last period

### 2. Continue Reading Section:
- Horizontal carousel of 3-5 books in progress
- Book cover + progress bar + "Continue" button
- Percentage complete

### 3. Recommended for You:
- 4-6 book suggestions based on history
- Grid layout with cover images
- "Add to Library" quick action

### 4. Reading Goals Card:
- Annual reading goal progress (e.g., 24/50 books)
- Monthly target tracker
- Motivational message
- Edit goal button

### 5. Recent Activity Timeline:
- Last 5 activities with timestamps
- Icons for different actions (finished book, bookmarked, reviewed)
- Relative time (e.g., "2 hours ago")

### 6. Genres Chart:
- Donut chart showing reading preferences by genre
- Interactive legend
- Top 3 genres highlighted

### 7. Achievements/Badges:
- Unlocked badges (First book, 10 books, Night owl, etc.)
- Progress to next badge
- Gamification elements

## Quick Actions Bar (top of page):
- "Browse Library" button
- "Continue Last Book" button
- Search bar
- Notification bell with badge
- Profile dropdown

## Stats Overview (top of dashboard):
- 4 stat cards in row:
  * Total books read
  * Hours spent reading
  * Current streak
  * Books in library
- Animated counters on page load
- Icon for each stat

## Responsive Behavior:
- Desktop: 3-column grid
- Tablet: 2-column grid
- Mobile: Single column stacked
- Reorder widgets by priority on mobile

## Interactive Elements:
- Hover effects on all cards (lift + shadow)
- Smooth transitions
- Skeleton loaders for async data
- Empty states with CTAs
- Pull-to-refresh on mobile

## Data Visualization:
- Use Chart.js or Recharts for graphs
- Animated chart rendering
- Responsive chart sizing
- Color-coded data points
- Interactive tooltips

Generate with TailwindCSS, Alpine.js, and include chart components with smooth animations.

# Copilot: Create a conversion-optimized subscription page:

## Page Header:
- Compelling headline: "Choose Your Perfect Reading Plan"
- Subheadline explaining value proposition
- Billing toggle: Monthly ↔ Annual (show savings %)

## Pricing Cards Layout:
- 3 cards side-by-side (stack on mobile)
- Equal height cards with flex layout
- Highlighted "Most Popular" middle card (larger, badge, glow effect)

## Card Structure for Each Plan:

### Free Plan Card:
- Plan name with icon
- Price: $0/month
- "Get Started" button (secondary style)
- Feature list (10 items max):
  ✓ Access to 100 free books
  ✓ Basic reader features
  ✓ Single device
  ✗ Offline reading
  ✗ Premium library access
  ✗ Priority support
- Use checkmarks (green) and x-marks (gray) for visual clarity

### Premium Plan Card (highlighted):
- "MOST POPULAR" badge at top
- Plan name with premium icon
- Price with strikethrough for annual discount: ~~$119.88~~ $99.99/year
- Prominent "Start Free Trial" button (primary style, larger)
- "7-day free trial, cancel anytime" text below button
- Comprehensive feature list:
  ✓ Unlimited book access
  ✓ Advanced reader (notes, highlights)
  ✓ Sync across all devices
  ✓ Offline reading
  ✓ Ad-free experience
  ✓ Early access to new releases
  ✓ Email support
- Subtle glow/border effect

### Enterprise Plan Card:
- Plan name with enterprise icon
- "Contact Sales" or custom pricing
- "Contact Us" button (outline style)
- Premium features + additions:
  ✓ Everything in Premium
  ✓ Team management (up to 50 users)
  ✓ Usage analytics
  ✓ Dedicated support
  ✓ Custom integration options
  ✓ Volume discounts

## Comparison Table (below cards):
- Detailed feature comparison matrix
- Sticky header when scrolling
- Responsive (horizontal scroll on mobile)
- Highlight differences

## FAQ Section:
- Accordion with common questions:
  * Can I cancel anytime?
  * What payment methods do you accept?
  * Do you offer student discounts?
  * Can I switch plans later?
  * Is there a refund policy?
- Smooth expand/collapse animations

## Trust Signals Section:
- Payment security badges (Stripe, SSL)
- Money-back guarantee badge
- "100,000+ happy readers" social proof
- Awards/recognition logos

## CTA Banner at Bottom:
- Final push: "Join thousands of readers today"
- Repeated primary CTA button
- No credit card required for trial

## Design Details:
- Card hover effects: subtle lift, stronger shadow
- Smooth transitions (200-300ms)
- Price animation when toggling billing period
- Feature list fade-in animation
- Gradient backgrounds for premium card
- Icons for all features
- Proper spacing and visual hierarchy

## Responsive Behavior:
- Desktop: 3 columns, equal width
- Tablet: 3 columns, slightly narrower
- Mobile: Stacked vertically, full width
- Sticky CTA button on mobile scroll

Generate with TailwindCSS, Alpine.js for toggle and animations, and include micro-interactions.

# Copilot: Create a comprehensive user settings page with tabbed interface:

## Page Layout:
- Horizontal tab navigation at top (sticky on scroll)
- Content area below tabs
- Save indicator (auto-save or save button)
- Breadcrumb: Dashboard > Settings

## Tab Navigation:
- Profile
- Account Security
- Reading Preferences
- Notifications
- Privacy
- Subscription & Billing
- Active tab highlighted with underline animation

## Profile Tab:
- Avatar upload section:
  * Current avatar (circular, 120px)
  * "Change Photo" button (opens file picker)
  * Crop and preview modal
  * Remove photo option
- Form fields:
  * Full Name (input)
  * Username (input, availability check)
  * Email (input, verified badge)
  * Bio (textarea, 200 char limit with counter)
  * Location (input with autocomplete)
  * Website (URL input with validation)
- Social media links (optional)
- "Save Changes" button (disabled until changes made)
- Success/error toast notifications

## Account Security Tab:
- Password change section:
  * Current password (with show/hide toggle)
  * New password (strength indicator)
  * Confirm new password
  * Requirements checklist (8+ chars, number, special char)
- Two-factor authentication:
  * Toggle switch to enable/disable
  * QR code setup modal
  * Backup codes display
- Active sessions list:
  * Device, location, last active
  * "Log out" button for each session
  * "Log out all other sessions" option
- Account deletion (at bottom, warning modal)

## Reading Preferences Tab:
- Default theme selector (Light/Sepia/Dark)
- Default font family dropdown
- Default font size slider
- Default line spacing slider
- Auto-save reading position toggle
- Reading goal setting (books per month/year)
- Preferred genres (multi-select chips)
- Language preferences
- Content filters (mature content toggle)

## Notifications Tab:
- Email notifications section:
  * New book releases (toggle)
  * Recommended books (toggle)
  * Reading reminders (toggle + time picker)
  * Subscription updates (toggle)
  * Newsletter (toggle)
- Push notifications (if enabled):
  * Reading streak reminders
  * Friend activity
  * New achievements
- Frequency selector (instant, daily digest, weekly)
- "Save Preferences" button

## Privacy Tab:
- Profile visibility (Public/Friends/Private)
- Show reading activity toggle
- Share reading stats toggle
- Allow recommendations based on history toggle
- Data download request button
- Privacy policy link
- Clear reading history button (with confirmation)

## Subscription & Billing Tab:
- Current plan card:
  * Plan name and price
  * Billing cycle
  * Next billing date
  * "Change Plan" button
  * "Cancel Subscription" button
- Payment method section:
  * Card info (last 4 digits, brand logo)
  * Expiry date
  * "Update Payment Method" button
  * Add payment method option
- Billing history table:
  * Date, amount, status, invoice download
  * Pagination for long history
- Subscription benefits reminder

## Design Elements:
- Form inputs with floating labels
- Validation feedback (inline errors)
- Success states with checkmarks
- Warning modals for destructive actions
- Disabled states for processing
- Loading spinners on save
- Auto-save indicator (optional)
- Unsaved changes warning on tab switch
- Responsive form layout (single column on mobile)

## Accessibility:
- Proper label associations
- Error announcements for screen readers
- Keyboard navigation support
- Focus management
- Clear focus indicators

Generate with TailwindCSS, Alpine.js for tabs and form interactions, and include validation logic.