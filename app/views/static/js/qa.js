function copyToClipboard(text) {
    navigator.clipboard.writeText(text).then(() => {
        alert('Link copied to clipboard');
    }).catch(() => {
        prompt('Copy this link', text);
    });
}

function copyPageLink() {
    copyToClipboard(window.location.href);
}

// Fetch user capabilities and adjust UI
async function loadUserCapabilities() {
    try {
        const res = await fetch('/api/v1/community/me');
        const data = await res.json();
        const askBtn = document.getElementById('ask-btn');
        if (askBtn) {
            if (data.is_authenticated && data.can_post_question) {
                askBtn.disabled = false;
                askBtn.classList.remove('opacity-50');
            } else {
                askBtn.disabled = true;
                askBtn.classList.add('opacity-50');
            }
        }

        // Toggle volunteer buttons visibility based on can_volunteer
        document.querySelectorAll('.btn-volunteer').forEach(el => {
            if (data.is_authenticated && data.can_volunteer) {
                el.style.display = '';
            } else {
                el.style.display = 'none';
            }
        });

        // Ensure only authenticated users can answer
        document.querySelectorAll('.btn-answer').forEach(el => {
            if (data.is_authenticated && data.can_answer) {
                el.style.display = '';
            } else {
                el.style.display = 'none';
            }
        });
    } catch (e) {
        console.warn('Could not load user capabilities', e);
    }
}


async function loadQuestions() {
    const container = document.getElementById('questions-list');
    const countSpan = document.getElementById('question-count');
    try {
        const res = await fetch('/api/v1/community/questions');
        const data = await res.json();
        container.innerHTML = '';
        if (!data.questions || data.questions.length === 0) {
            container.innerHTML = '<div class="text-center text-slate-500">No questions yet.</div>';
            countSpan.textContent = '0';
            return;
        }
        // Update counter
        countSpan.textContent = data.questions.length;
        data.questions.forEach(q => {
            const div = document.createElement('div');
            div.className = 'bg-white dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-lg p-4 md:p-5 hover:shadow-md transition-shadow';
            div.innerHTML = `
                <div class="flex items-start justify-between gap-4">
                    <div class="flex-1 min-w-0">
                        <a href="/qa/${q.id}" class="text-base md:text-lg font-semibold text-sky-600 dark:text-sky-400 hover:text-sky-700 dark:hover:text-sky-300 line-clamp-2">${q.title}</a>
                        <div class="text-xs text-slate-500 dark:text-slate-400 mt-1">Posted ${q.created_at || 'recently'}</div>
                        <p class="mt-2 text-sm text-slate-600 dark:text-slate-300 line-clamp-2">${q.excerpt || 'No description'}</p>
                    </div>
                    <div class="flex flex-col items-end gap-2 text-xs md:text-sm font-medium text-slate-500 dark:text-slate-400 whitespace-nowrap">
                        <span class="inline-flex items-center gap-1">
                            <span class="text-sky-600 dark:text-sky-400 font-semibold">${q.answers_count || 0}</span>
                            answers
                        </span>
                    </div>
                </div>
                <div class="mt-3 flex flex-wrap items-center gap-2">
                    <button class="btn-answer text-xs font-medium text-slate-600 dark:text-slate-300 hover:text-sky-600 dark:hover:text-sky-400" data-id="${q.id}">Answer</button>
                    <button class="btn-volunteer text-xs font-medium text-slate-600 dark:text-slate-300 hover:text-sky-600 dark:hover:text-sky-400" data-id="${q.id}">Volunteer</button>
                    <button class="btn-share text-xs font-medium text-slate-600 dark:text-slate-300 hover:text-sky-600 dark:hover:text-sky-400" data-id="${q.id}">Copy Link</button>
                </div>
            `;
            container.appendChild(div);
        });
        // After rendering questions, reload capabilities to toggle buttons
        await loadUserCapabilities();
    } catch (e) {
        container.innerHTML = '<div class="text-center text-error">Error loading questions</div>';
        countSpan.textContent = '0';
    }
}

document.addEventListener('DOMContentLoaded', function () {
    loadQuestions();
});

function openAskModal() {
    document.getElementById('ask-modal').classList.remove('hidden');
    document.getElementById('ask-modal').classList.add('flex');
}

function closeAskModal() {
    document.getElementById('ask-modal').classList.remove('flex');
    document.getElementById('ask-modal').classList.add('hidden');
}

async function submitQuestion() {
    const title = document.getElementById('ask-title').value.trim();
    const content = document.getElementById('ask-content').value.trim();
    const bookId = document.getElementById('ask-book').value;
    const commSelect = document.getElementById('ask-communities');
    const communityIds = Array.from(commSelect.selectedOptions).map(opt => opt.value);
    if (!title || !content || !bookId || !communityIds.length) { alert('All fields required'); return; }

    try {
        const res = await fetch('/api/v1/community/questions', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ title, content, book_id: bookId, community_ids: communityIds })
        });
        if (res.status === 201) {
            alert('Question posted');
            location.reload();
        } else if (res.status === 403) {
            const data = await res.json();
            alert(data.error || 'Permission denied');
        } else {
            const data = await res.json();
            alert(data.error || 'Error posting question');
        }
    } catch (e) {
        alert('Network error');
    }
}
// Load books and communities for ask modal
async function loadAskModalOptions() {
    // Books
    try {
        const res = await fetch('/api/v1/books?limit=100');
        const data = await res.json();
        const bookSel = document.getElementById('ask-book');
        if (data.books) {
            data.books.forEach(b => {
                const opt = document.createElement('option');
                opt.value = b.id;
                opt.textContent = b.title;
                bookSel.appendChild(opt);
            });
        }
    } catch {}
    // Communities
    try {
        const res = await fetch('/api/v1/community/book-clubs?filter=my_clubs&limit=100');
        const data = await res.json();
        const commSel = document.getElementById('ask-communities');
        commSel.innerHTML = '';
        if (data.clubs) {
            data.clubs.forEach(c => {
                const opt = document.createElement('option');
                opt.value = c.id;
                opt.textContent = c.name;
                commSel.appendChild(opt);
            });
        }
    } catch {}
}

// Hook modal open to load options
function openAskModal() {
    loadAskModalOptions();
    document.getElementById('ask-modal').classList.remove('hidden');
    document.getElementById('ask-modal').classList.add('flex');
}

document.addEventListener('click', function (e) {
    if (e.target && e.target.classList.contains('btn-share')) {
        const id = e.target.getAttribute('data-id');
        copyToClipboard(window.location.origin + '/qa/' + id);
    }
    if (e.target && e.target.classList.contains('btn-volunteer')) {
        const id = e.target.getAttribute('data-id');
        const msg = prompt('Message for reviewers (optional)');
        fetch('/api/v1/community/questions/' + id + '/volunteer', {
            method: 'POST', headers: {'Content-Type':'application/json'}, body: JSON.stringify({message: msg})
        }).then(async r => {
            const d = await r.json();
            if (r.status === 201) { alert('Volunteer submitted'); }
            else if (r.status === 403) { alert(d.error || 'Permission denied'); }
            else { alert(d.error || 'Error'); }
        }).catch(()=>alert('Network error'));
    }
    if (e.target && e.target.classList.contains('btn-answer')) {
        const id = e.target.getAttribute('data-id');
        const ans = prompt('Write your answer');
        if (!ans) return;
        fetch('/api/v1/community/questions/' + id + '/answers', {
            method: 'POST', headers: {'Content-Type':'application/json'}, body: JSON.stringify({content: ans})
        }).then(r => r.json()).then(d => { if (d.error) alert(d.error); else alert('Answer posted'); location.reload(); }).catch(()=>alert('Network error'));
    }
});

// Load capabilities on page load
document.addEventListener('DOMContentLoaded', loadUserCapabilities);
