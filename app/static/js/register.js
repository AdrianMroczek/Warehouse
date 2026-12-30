document.addEventListener('DOMContentLoaded', () => {
    const form = document.getElementById('registerForm');
    if (!form) return;

    form.addEventListener('submit', async (event) => {
        event.preventDefault();
        clearStatusMessage();

        const emailInput = document.getElementById('registerEmail');
        const passwordInput = document.getElementById('registerPassword');
        const confirmInput = document.getElementById('registerPasswordConfirm');
        const email = emailInput.value.trim();
        const password = passwordInput.value;
        const passwordConfirm = confirmInput.value;

        if (password !== passwordConfirm) {
            passwordInput.value = '';
            confirmInput.value = '';
            showStatusMessage('Hasła muszą być identyczne.', 'warning');
            return;
        }

        try {
            const registerResponse = await fetch('/api/auth/register', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ email, password }),
            });

            if (!registerResponse.ok) {
                const message = await extractErrorMessage(registerResponse, 'Nie udało się założyć konta.');
                passwordInput.value = '';
                confirmInput.value = '';
                showStatusMessage(message, 'danger');
                return;
            }

            const loginResponse = await fetch('/api/auth/login', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ email, password }),
            });

            if (loginResponse.ok) {
                const data = await loginResponse.json();
                setToken(data.access_token);
                window.location.href = '/';
                return;
            }

            window.location.href = '/login';
        } catch (_) {
            passwordInput.value = '';
            confirmInput.value = '';
            showStatusMessage('Nie udało się połączyć z API podczas rejestracji.', 'danger');
        }
    });
});
