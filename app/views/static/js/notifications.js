// Poll notifications endpoint and update the bell/drawer
document.addEventListener('DOMContentLoaded', function () {
    const btn = document.getElementById('notification-btn');
    const drawer = document.getElementById('notification-drawer');
    const list = document.getElementById('notifications-list');
    const countEl = document.getElementById('notification-count');

    let isOpen = false;

    async function fetchNotifications() {
        try {
            const res = await fetch('/api/v1/community/notifications?limit=5');
            if (!res.ok) return;
            const data = await res.json();
            const items = data.notifications || data.items || [];
            // Update count of unread if available
            let unread = 0;
            items.forEach(i => { if (!i.get('is_read') && !i.is_read) unread += 1; });
            if (unread > 0) {
                countEl.textContent = unread;
                countEl.classList.remove('hidden');
            } else {
                countEl.classList.add('hidden');
            }

            // Render list
            list.innerHTML = '';
            if (!items.length) {
                list.innerHTML = '<div class="text-slate-500">No notifications</div>';
                return;
            }
            items.forEach(n => {
                const a = document.createElement('a');
                a.href = n.action_url || '#';
                a.className = 'block p-2 rounded hover:bg-slate-50 dark:hover:bg-slate-700';
                a.textContent = n.content || n.notification_type || 'Notification';
                a.setAttribute('data-notification-id', n.id || n._id || n['id']);
                if (!n.is_read && !n.isRead && !n.get) a.classList.add('font-semibold');
                list.appendChild(a);
            });
        } catch (e) {
            // ignore
        }
    }

    btn && btn.addEventListener('click', function (e) {
        isOpen = !isOpen;
        if (isOpen) {
            drawer.classList.remove('hidden');
            fetchNotifications();
        } else {
            drawer.classList.add('hidden');
        }
    });

    // Mark notification read when clicked inside drawer
    list && list.addEventListener('click', function (e) {
        const a = e.target.closest('[data-notification-id]');
        if (!a) return;
        const nid = a.getAttribute('data-notification-id');
        // Mark read via API
        fetch('/api/v1/community/notifications/' + nid + '/read', { method: 'PUT' })
            .then(async r => {
                if (r.ok) {
                    a.classList.remove('font-semibold');
                    // update count
                    const res = await fetch('/api/v1/community/notifications/unread-count');
                    if (res.ok) {
                        const d = await res.json();
                        if (d.unread_count && d.unread_count > 0) {
                            countEl.textContent = d.unread_count;
                            countEl.classList.remove('hidden');
                        } else {
                            countEl.classList.add('hidden');
                        }
                    }
                }
            }).catch(()=>{});
    });

    // Add mark-all-read via header link if present
    const viewAllLink = document.querySelector('#notification-drawer a[href="/community/notifications"]');
    if (viewAllLink) {
        const markAllBtn = document.createElement('button');
        markAllBtn.className = 'ml-2 text-xs text-slate-500';
        markAllBtn.textContent = 'Mark all read';
        markAllBtn.addEventListener('click', function (ev) {
            ev.preventDefault();
            fetch('/api/v1/community/notifications/mark-all-read', { method: 'PUT' })
                .then(async r => { if (r.ok) { countEl.classList.add('hidden'); await fetchNotifications(); } });
        });
        viewAllLink.parentElement.appendChild(markAllBtn);
    }

    // Poll every 20 seconds
    fetchNotifications();
    setInterval(fetchNotifications, 20000);
    
    // Setup Socket.IO real-time notifications
    (async function setupSocket() {
        try {
            const meRes = await fetch('/api/v1/community/me');
            if (!meRes.ok) return;
            const me = await meRes.json();
            if (!me || !me.is_authenticated || !me.user_id) return;

            const socket = io();
            socket.on('connect', () => {
                socket.emit('join', { user_id: me.user_id });
            });

            socket.on('notification', (payload) => {
                try {
                    // Prepend to list and update count
                    const nid = payload.id || payload._id || payload.id_str || '';
                    const a = document.createElement('a');
                    a.href = payload.action_url || '#';
                    a.className = 'block p-2 rounded hover:bg-slate-50 dark:hover:bg-slate-700 font-semibold';
                    a.textContent = payload.content || payload.notification_type || 'Notification';
                    a.setAttribute('data-notification-id', nid);
                    list.insertBefore(a, list.firstChild);

                    // update badge
                    let cur = parseInt(countEl.textContent || '0', 10) || 0;
                    cur += 1;
                    countEl.textContent = cur;
                    countEl.classList.remove('hidden');
                    // show transient toast
                    createToast({ title: 'Notification', message: payload.content || '', url: payload.action_url });
                } catch (e) { }
            });
        } catch (e) {
            // ignore
        }
    })();
});


// Create a transient toast notification in the bottom-right `#toast-container`
function createToast({ title, message, url }) {
    try {
        const container = document.getElementById('toast-container');
        if (!container) return;

        const wrap = document.createElement('div');
        wrap.className = 'toast-item bg-white dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded shadow-lg p-3 pointer-events-auto max-w-sm animate-fade-in';

        const inner = document.createElement('div');
        inner.className = 'flex items-start space-x-3';

        const content = document.createElement('div');
        content.className = 'flex-1';
        const h = document.createElement('div');
        h.className = 'font-semibold text-sm';
        h.textContent = title || 'Notification';
        const p = document.createElement('div');
        p.className = 'text-sm text-slate-700 dark:text-slate-300 mt-1';
        p.textContent = message || '';
        content.appendChild(h);
        content.appendChild(p);

        const closeBtn = document.createElement('button');
        closeBtn.className = 'ml-2 text-slate-400 hover:text-slate-600';
        closeBtn.innerHTML = '&times;';
        closeBtn.addEventListener('click', () => { wrap.remove(); });

        inner.appendChild(content);
        inner.appendChild(closeBtn);
        wrap.appendChild(inner);

        if (url) {
            wrap.style.cursor = 'pointer';
            wrap.addEventListener('click', () => { window.location.href = url; });
        }

        container.appendChild(wrap);

        // Auto remove after 6s
        setTimeout(() => { try { wrap.remove(); } catch (e) {} }, 6000);
    } catch (e) {}
}
