/* CabrOS appearance control. MIT. */
(() => {
    const key = 'pico.cabros.appearance';
    const root = document.documentElement;
    try {
        if (localStorage.getItem(key) === 'dark') root.dataset.appearance = 'dark';
    } catch {
        // The switch remains usable when storage is disabled.
    }

    document.addEventListener('DOMContentLoaded', () => {
        const control = document.querySelector('.appearance-switch');
        const buttons = control.querySelectorAll('button[data-appearance]');
        const update = () => {
            const active = root.dataset.appearance || 'light';
            for (const button of buttons) {
                button.setAttribute('aria-pressed', String(button.dataset.appearance === active));
            }
        };
        control.addEventListener('click', event => {
            const button = event.target.closest('button[data-appearance]');
            if (!button) return;
            root.dataset.appearance = button.dataset.appearance;
            update();
            try {
                localStorage.setItem(key, root.dataset.appearance);
            } catch {
                // Apply the selection on the current page even without storage.
            }
        });
        update();
        control.hidden = false;
    });
})();
