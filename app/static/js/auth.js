const AUTH_TOKEN_KEY = 'warehouse_access_token';

function getToken() {
    return localStorage.getItem(AUTH_TOKEN_KEY);
}

function setToken(token) {
    localStorage.setItem(AUTH_TOKEN_KEY, token);
}

function clearToken() {
    localStorage.removeItem(AUTH_TOKEN_KEY);
}

function getAuthHeaders(extraHeaders = {}) {
    const token = getToken();
    if (!token) {
        return { ...extraHeaders };
    }
    return {
        ...extraHeaders,
        Authorization: `Bearer ${token}`,
    };
}

function showStatusMessage(message, type = 'danger') {
    const container = document.getElementById('statusMessage');
    if (!container) return;
    container.className = `alert alert-${type}`;
    container.textContent = message;
}

function clearStatusMessage() {
    const container = document.getElementById('statusMessage');
    if (!container) return;
    container.className = 'alert d-none';
    container.textContent = '';
}

async function extractErrorMessage(response, fallback) {
    try {
        const data = await response.json();
        if (data && typeof data.detail === 'string') {
            return data.detail;
        }
        if (data && Array.isArray(data.detail) && data.detail.length > 0) {
            return data.detail.map(item => item.msg || String(item)).join(', ');
        }
    } catch (_) {
        // Non-JSON error response; fall back to default message.
    }
    return `${fallback} (HTTP ${response.status})`;
}

function updateNavbarUser(user) {
    const navGuest = document.getElementById('navGuest');
    const navUser = document.getElementById('navUser');
    const navMyOrders = document.getElementById('navMyOrders');
    const navUserEmail = document.getElementById('navUserEmail');
    const navUserRole = document.getElementById('navUserRole');

    if (user) {
        if (navGuest) navGuest.classList.add('d-none');
        if (navUser) navUser.classList.remove('d-none');
        if (navMyOrders) navMyOrders.classList.remove('d-none');
        if (navUserEmail) navUserEmail.textContent = user.email;
        if (navUserRole) navUserRole.textContent = user.role;
    } else {
        if (navGuest) navGuest.classList.remove('d-none');
        if (navUser) navUser.classList.add('d-none');
        if (navMyOrders) navMyOrders.classList.add('d-none');
        if (navUserEmail) navUserEmail.textContent = '';
        if (navUserRole) navUserRole.textContent = '';
    }
}

async function refreshAuthState() {
    if (!getToken()) {
        updateNavbarUser(null);
        return null;
    }
    try {
        const response = await fetch('/api/auth/me', {
            headers: getAuthHeaders(),
        });
        if (response.status === 401) {
            clearToken();
            updateNavbarUser(null);
            return null;
        }
        if (!response.ok) {
            updateNavbarUser(null);
            return null;
        }
        const user = await response.json();
        updateNavbarUser(user);
        return user;
    } catch (_) {
        updateNavbarUser(null);
        return null;
    }
}

function logoutUser() {
    clearToken();
    updateNavbarUser(null);
    window.location.href = '/';
}

document.addEventListener('DOMContentLoaded', () => {
    const logoutBtn = document.getElementById('logoutBtn');
    if (logoutBtn) {
        logoutBtn.addEventListener('click', logoutUser);
    }
    refreshAuthState();
});
