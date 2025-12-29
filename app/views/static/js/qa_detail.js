document.addEventListener('DOMContentLoaded', function () {
    const id = QUESTION_ID || window.location.pathname.split('/').pop();
    async function loadQuestion() {
        try {
            const res = await fetch('/api/v1/community/questions/' + id);
            if (!res.ok) throw new Error('Not found');
            const data = await res.json();
            const q = data;
            // Render question with Markdown content (sanitized)
            const mdHtml = DOMPurify.sanitize(marked.parse(q.content || ''));
            document.getElementById('question-container').innerHTML = `
                <h2 class="text-xl font-semibold">${q.title}</h2>
                <div class="text-xs text-slate-500">Posted by ${q.user ? q.user.username : q.user_id} • ${q.created_at}</div>
                <div class="mt-3 text-sm text-slate-700 dark:text-slate-300 question-content">${mdHtml}</div>
            `;

            const answersContainer = document.getElementById('answers-container');
            answersContainer.innerHTML = '<h3 class="font-semibold">Answers</h3>';
            q.answers.forEach(a => {
                const el = document.createElement('div');
                el.className = 'bg-white dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded p-3 mt-3';
                const ansHtml = DOMPurify.sanitize(marked.parse(a.content || ''));
                el.innerHTML = `<div class="text-sm text-slate-700 dark:text-slate-300 answer-content">${ansHtml}</div><div class="text-xs text-slate-500">by ${a.user_id}</div>`;
                // Accept button placeholder (will be enabled for question author via capabilities)
                const acceptBtn = document.createElement('button');
                acceptBtn.className = 'ml-2 text-sm px-2 py-1 rounded border accept-answer-btn';
                acceptBtn.textContent = a.is_accepted ? 'Accepted' : 'Accept';
                acceptBtn.setAttribute('data-answer-id', a.id);
                if (a.is_accepted) acceptBtn.disabled = true;
                el.appendChild(acceptBtn);
                answersContainer.appendChild(el);
            });

            document.getElementById('copy-q-link').addEventListener('click', function () {
                navigator.clipboard.writeText(window.location.href).then(()=>alert('Link copied'));
            });
        } catch (e) {
            document.getElementById('question-container').innerText = 'Question not found';
        }
    }
    loadQuestion();
    // Wire accept answer click handler
    document.addEventListener('click', function (e) {
        if (e.target && e.target.classList.contains('accept-answer-btn')) {
            const aid = e.target.getAttribute('data-answer-id');
            if (!confirm('Accept this answer?')) return;
            fetch('/api/v1/community/questions/' + id + '/answers/' + aid + '/accept', { method: 'POST' })
                .then(async r => {
                    const d = await r.json();
                    if (r.status === 200) { alert('Answer accepted'); location.reload(); }
                    else if (r.status === 403) { alert(d.error || 'Permission denied'); }
                    else { alert(d.error || 'Error'); }
                }).catch(()=>alert('Network error'));
        }
    });
});
