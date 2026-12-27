
document.addEventListener('DOMContentLoaded', function () {

    const searchForm = document.getElementById('searchForm');
    const resultsContainer = document.getElementById('vehicleResults');

    if (!searchForm || !resultsContainer) {
        return;
    }

    const inputs = searchForm.querySelectorAll('input');

    let searchTimer;
    let controller;

    async function performSearch() {

        const formData = new FormData(searchForm);
        const params = new URLSearchParams(formData);

        if (controller) {
            controller.abort();
        }

        controller = new AbortController();

        try {

            const response = await fetch(
                `${searchForm.action || window.location.pathname}?${params}`,
                {
                    headers: {
                        'X-Requested-With': 'XMLHttpRequest'
                    },
                    signal: controller.signal
                }
            );

            if (!response.ok) {
                throw new Error('Search request failed.');
            }

            const html = await response.text();

            resultsContainer.innerHTML = html;

            const newUrl = params.toString()
                ? `${window.location.pathname}?${params}`
                : window.location.pathname;

            window.history.replaceState({}, '', newUrl);

        } catch (error) {

            if (error.name !== 'AbortError') {
                console.error('Live search error:', error);
            }

        }

    }

    inputs.forEach(function (input) {

        input.addEventListener('input', function () {

            clearTimeout(searchTimer);

            searchTimer = setTimeout(performSearch, 300);

        });

    });

    searchForm.addEventListener('submit', function (event) {

        event.preventDefault();

        clearTimeout(searchTimer);
        performSearch();

    });

});
