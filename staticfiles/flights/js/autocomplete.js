document.addEventListener('htmx:afterSwap', function(evt) {
    if (evt.detail.target.id === 'departure-results' || evt.detail.target.id === 'arrival-results') {
        const results = evt.detail.target;
        if (results.children.length > 0) {
            results.classList.add('show');
        } else {
            results.classList.remove('show');
        }
    }
});

// Close dropdown when clicking outside
document.addEventListener('click', function(e) {
    if (!e.target.closest('.autocomplete-results') && !e.target.closest('input')) {
        document.querySelectorAll('.autocomplete-results').forEach(r => r.classList.remove('show'));
    }
});
