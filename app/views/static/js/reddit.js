document.addEventListener('DOMContentLoaded', function () {
    document.querySelectorAll('.post-card .upvote').forEach(btn => {
        btn.addEventListener('click', (e) => {
            const scoreEl = btn.parentElement.querySelector('.score');
            let val = parseInt(scoreEl.textContent || '0', 10);
            scoreEl.textContent = val + 1;
        });
    });

    document.querySelectorAll('.post-card .downvote').forEach(btn => {
        btn.addEventListener('click', (e) => {
            const scoreEl = btn.parentElement.querySelector('.score');
            let val = parseInt(scoreEl.textContent || '0', 10);
            scoreEl.textContent = val - 1;
        });
    });
});
