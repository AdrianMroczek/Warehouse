document.addEventListener('DOMContentLoaded', () => {
    const form = document.getElementById('loginForm');
    if (!form) return;

    form.addEventListener('submit', async (event) => {
        event.preventDefault();
        clearStatusMessage();

        const emailInput = document.getElementById('loginEmail');
        const passwordInput = document.getElementById('loginPassword');
        const email = emailInput.value.trim();
        const password = passwordInput.value;

        try {
            const response = await fetch('/api/auth/login', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ email, password }),
            });

            if (response.ok) {
                const data = await response.json();
                setToken(data.access_token);
                window.location.href = '/';
                return;
            }

            const message = await extractErrorMessage(response, 'Nie udało się zalogować.');
            passwordInput.value = '';
            showStatusMessage(message, 'danger');
        } catch (_) {
            passwordInput.value = '';
            showStatusMessage('Nie udało się połączyć z API podczas logowania.', 'danger');
        }
    });
});
