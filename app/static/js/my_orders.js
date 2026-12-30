const ORDER_STATUS_META = {
    created: { label: 'Utworzone', badgeClass: 'bg-primary' },
    completed: { label: 'Zakończone', badgeClass: 'bg-success' },
    cancelled: { label: 'Anulowane', badgeClass: 'bg-secondary' },
};

function formatOrderDate(isoString) {
    const parsed = new Date(isoString);
    if (Number.isNaN(parsed.getTime())) {
        return isoString || '-';
    }
    return parsed.toLocaleString('pl-PL');
}

function createStatusBadge(status) {
    const meta = ORDER_STATUS_META[status] || { label: status, badgeClass: 'bg-secondary' };
    const badge = document.createElement('span');
    badge.className = `badge ${meta.badgeClass}`;
    badge.textContent = meta.label;
    return badge;
}

function formatLineTotal(unitPriceStr, quantity) {
    const match = String(unitPriceStr).match(/^(-?)(\d+)(?:\.(\d{1,2}))?$/);
    if (!match) {
        return '-';
    }
    const sign = match[1] === '-' ? -1 : 1;
    const zloty = parseInt(match[2], 10);
    const grosze = parseInt((match[3] || '').padEnd(2, '0'), 10);
    const totalGrosze = sign * (zloty * 100 + grosze) * quantity;
    const absGrosze = Math.abs(totalGrosze);
    const prefix = totalGrosze < 0 ? '-' : '';
    return `${prefix}${Math.floor(absGrosze / 100)}.${String(absGrosze % 100).padStart(2, '0')} zł`;
}

function hideAllOrderSections() {
    ['ordersAuthPrompt', 'ordersEmpty', 'ordersCard', 'orderDetailsCard'].forEach(id => {
        const el = document.getElementById(id);
        if (el) el.classList.add('d-none');
    });
}

function showElement(id) {
    const el = document.getElementById(id);
    if (el) el.classList.remove('d-none');
}

function hideElement(id) {
    const el = document.getElementById(id);
    if (el) el.classList.add('d-none');
}

function renderOrdersTable(orders) {
    const tbody = document.getElementById('ordersTableBody');
    if (!tbody) return;
    tbody.textContent = '';

    orders.forEach(order => {
        const tr = document.createElement('tr');

        const idTd = document.createElement('td');
        idTd.textContent = `#${order.id}`;
        tr.appendChild(idTd);

        const dateTd = document.createElement('td');
        dateTd.textContent = formatOrderDate(order.created_at);
        tr.appendChild(dateTd);

        const statusTd = document.createElement('td');
        statusTd.appendChild(createStatusBadge(order.status));
        tr.appendChild(statusTd);

        const amountTd = document.createElement('td');
        amountTd.textContent = `${order.total_amount} zł`;
        tr.appendChild(amountTd);

        const actionTd = document.createElement('td');
        const btn = document.createElement('button');
        btn.type = 'button';
        btn.className = 'btn btn-sm btn-outline-primary order-details-btn';
        btn.dataset.orderId = String(order.id);
        btn.textContent = 'Szczegóły';
        actionTd.appendChild(btn);
        tr.appendChild(actionTd);

        tbody.appendChild(tr);
    });
}

function renderOrderDetails(order) {
    const title = document.getElementById('orderDetailsTitle');
    const meta = document.getElementById('orderDetailsMeta');
    const tbody = document.getElementById('orderDetailsBody');
    if (!title || !meta || !tbody) return;

    title.textContent = `Szczegóły zamówienia #${order.id}`;
    const statusLabel = (ORDER_STATUS_META[order.status] || { label: order.status }).label;
    meta.textContent = `Data: ${formatOrderDate(order.created_at)} | Status: ${statusLabel} | Łącznie: ${order.total_amount} zł`;

    tbody.textContent = '';
    (order.items || []).forEach(item => {
        const tr = document.createElement('tr');

        const productTd = document.createElement('td');
        productTd.textContent = item.product_name || `Produkt #${item.product_id}`;
        tr.appendChild(productTd);

        const skuTd = document.createElement('td');
        skuTd.textContent = item.sku || '-';
        tr.appendChild(skuTd);

        const qtyTd = document.createElement('td');
        qtyTd.textContent = String(item.quantity);
        tr.appendChild(qtyTd);

        const unitPriceTd = document.createElement('td');
        unitPriceTd.textContent = `${item.unit_price} zł`;
        tr.appendChild(unitPriceTd);

        const totalTd = document.createElement('td');
        totalTd.textContent = formatLineTotal(item.unit_price, item.quantity);
        tr.appendChild(totalTd);

        tbody.appendChild(tr);
    });

    showElement('orderDetailsCard');
}

async function loadOrderDetails(orderId) {
    clearStatusMessage();
    try {
        const response = await fetch(`/api/my/orders/${encodeURIComponent(orderId)}`, {
            headers: getAuthHeaders(),
        });

        if (response.status === 401) {
            clearToken();
            updateNavbarUser(null);
            hideAllOrderSections();
            showElement('ordersAuthPrompt');
            return;
        }

        if (!response.ok) {
            const message = await extractErrorMessage(response, 'Nie udało się pobrać szczegółów zamówienia.');
            showStatusMessage(message, 'danger');
            return;
        }

        const order = await response.json();
        renderOrderDetails(order);
    } catch (_) {
        showStatusMessage('Nie udało się połączyć z API podczas pobierania szczegółów zamówienia.', 'danger');
    }
}

async function loadMyOrders() {
    clearStatusMessage();
    hideAllOrderSections();

    if (!getToken()) {
        showElement('ordersAuthPrompt');
        return;
    }

    try {
        const response = await fetch('/api/my/orders', {
            headers: getAuthHeaders(),
        });

        if (response.status === 401) {
            clearToken();
            updateNavbarUser(null);
            showElement('ordersAuthPrompt');
            return;
        }

        if (!response.ok) {
            const message = await extractErrorMessage(response, 'Nie udało się pobrać zamówień.');
            showStatusMessage(message, 'danger');
            return;
        }

        const orders = await response.json();
        if (!Array.isArray(orders) || orders.length === 0) {
            showElement('ordersEmpty');
            return;
        }

        renderOrdersTable(orders);
        showElement('ordersCard');
    } catch (_) {
        showStatusMessage('Nie udało się połączyć z API podczas pobierania zamówień.', 'danger');
    }
}

document.addEventListener('DOMContentLoaded', () => {
    const tbody = document.getElementById('ordersTableBody');
    if (tbody) {
        tbody.addEventListener('click', (event) => {
            const btn = event.target.closest('.order-details-btn');
            if (!btn) return;
            const orderId = btn.dataset.orderId;
            if (orderId) {
                loadOrderDetails(orderId);
            }
        });
    }

    const closeBtn = document.getElementById('closeOrderDetails');
    if (closeBtn) {
        closeBtn.addEventListener('click', () => hideElement('orderDetailsCard'));
    }

    loadMyOrders();
});
