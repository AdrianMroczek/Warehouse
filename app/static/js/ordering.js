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

async function orderProduct(productId) {
    const btn = document.getElementById(`btn-${productId}`);
    const qtyBadge = document.getElementById(`qty-${productId}`);
    const orderQtyInput = document.getElementById(`order-qty-${productId}`);
    if (!btn || !qtyBadge || !orderQtyInput) return;

    const quantity = parseInt(orderQtyInput.value, 10);
    if (Number.isNaN(quantity) || quantity <= 0) {
        showStatusMessage('Proszę wprowadzić prawidłową ilość do zamówienia.', 'warning');
        return;
    }

    try {
        const response = await fetch(`/api/products/${productId}/order?order_quantity=${encodeURIComponent(quantity)}`, {
            method: 'POST',
        });

        if (response.ok) {
            const data = await response.json();
            qtyBadge.textContent = `${data.remaining} szt.`;
            orderQtyInput.max = String(data.remaining);
            orderQtyInput.dataset.maxQty = String(data.remaining);

            if (data.remaining <= 0) {
                qtyBadge.classList.remove('bg-success');
                qtyBadge.classList.add('bg-danger');
                qtyBadge.textContent = 'Brak w magazynie';
                btn.disabled = true;
                orderQtyInput.disabled = true;
            }

            showStatusMessage(`Sukces: ${data.message}`, 'success');
        } else {
            const message = await extractErrorMessage(response, 'Nie udało się złożyć zamówienia.');
            if (response.status === 409) {
                btn.disabled = true;
                orderQtyInput.disabled = true;
            }
            showStatusMessage(`Błąd: ${message}`, 'danger');
        }
    } catch (error) {
        showStatusMessage('Nie udało się połączyć z API.', 'danger');
    }
}