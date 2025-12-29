document.addEventListener('DOMContentLoaded', function () {
    const list = document.getElementById('moderation-list');
    const refreshBtn = document.getElementById('refresh-btn');

    async function fetchReports() {
        try {
            list.innerHTML = '<div class="text-slate-500">Loading reports...</div>';
            const res = await fetch('/api/v1/community/reports');
            if (!res.ok) {
                list.innerHTML = '<div class="text-red-500">Failed to load reports</div>';
                return;
            }
            const data = await res.json();
            const reports = data.reports || [];
            if (!reports.length) {
                list.innerHTML = '<div class="text-slate-500">No pending reports</div>';
                return;
            }

            list.innerHTML = '';
            reports.forEach(r => {
                const card = document.createElement('div');
                card.className = 'bg-white dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded p-4';

                const header = document.createElement('div');
                header.className = 'flex justify-between items-start';
                header.innerHTML = `<div>
                    <div class="font-semibold">${r.target_type || 'Content'}</div>
                    <div class="text-xs text-slate-500">Reported by ${r.reporter_id || 'unknown'} • ${new Date(r.created_at || Date.now()).toLocaleString()}</div>
                </div>`;

                const body = document.createElement('div');
                body.className = 'mt-3 text-sm text-slate-700 dark:text-slate-300';
                body.textContent = r.description || r.reason || 'No description provided';

                const actions = document.createElement('div');
                actions.className = 'mt-3 flex space-x-2';

                const btnDelete = document.createElement('button');
                btnDelete.className = 'px-2 py-1 bg-red-600 text-white rounded text-sm';
                btnDelete.textContent = 'Delete content';
                btnDelete.addEventListener('click', () => handleAction(r.id, 'delete', card));

                const btnDismiss = document.createElement('button');
                btnDismiss.className = 'px-2 py-1 bg-slate-200 dark:bg-slate-700 rounded text-sm';
                btnDismiss.textContent = 'Dismiss';
                btnDismiss.addEventListener('click', () => handleAction(r.id, 'dismiss', card));

                const btnWarn = document.createElement('button');
                btnWarn.className = 'px-2 py-1 bg-yellow-500 text-white rounded text-sm';
                btnWarn.textContent = 'Warn user';
                btnWarn.addEventListener('click', () => handleAction(r.id, 'warn', card));

                actions.appendChild(btnDelete);
                actions.appendChild(btnDismiss);
                actions.appendChild(btnWarn);

                card.appendChild(header);
                card.appendChild(body);
                card.appendChild(actions);

                list.appendChild(card);
            });
        } catch (e) {
            list.innerHTML = '<div class="text-red-500">Error loading reports</div>';
        }
    }

    async function handleAction(reportId, action, cardEl) {
        if (!confirm(`Are you sure you want to ${action} this report?`)) return;
        try {
            const res = await fetch('/api/v1/community/reports/' + reportId, {
                method: 'PUT',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ action })
            });
            const d = await res.json();
            if (res.ok) {
                cardEl.remove();
                // show a toast using existing createToast if available
                if (window.createToast) window.createToast({ title: 'Moderation', message: d.message || 'Action applied' });
            } else {
                alert(d.error || 'Failed to apply action');
            }
        } catch (e) {
            alert('Network error');
        }
    }

    refreshBtn && refreshBtn.addEventListener('click', fetchReports);
    fetchReports();
});
