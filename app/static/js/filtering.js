document.addEventListener('DOMContentLoaded', () => {
    loadCategories();
    loadProducts();

    const applyFiltersBtn = document.getElementById('applyFilters');
    if (applyFiltersBtn) {
        applyFiltersBtn.addEventListener('click', () => {
            clearStatusMessage();
            const filters = {
                name: document.getElementById('nameFilter').value,
                category_id: document.getElementById('categoryFilter').value,
                price: document.getElementById('priceFilter').value,
                status: document.getElementById('availabilityFilter').value,
            };
            loadProducts(filters);
        });
    }

    const tbody = document.querySelector('table tbody');
    if (tbody) {
        tbody.addEventListener('click', (event) => {
            const button = event.target.closest('.order-btn');
            if (!button || button.disabled) return;
            const productId = button.dataset.productId;
            if (productId) {
                orderProduct(productId);
            }
        });

        tbody.addEventListener('input', (event) => {
            const input = event.target.closest('.order-qty-input');
            if (!input) return;
            const maxQty = parseInt(input.dataset.maxQty || input.max, 10);
            const currentVal = parseInt(input.value, 10);
            if (!Number.isNaN(maxQty) && !Number.isNaN(currentVal) && currentVal > maxQty) {
                input.value = String(maxQty);
            }
        });
    }
});

async function loadCategories() {
    try {
        const response = await fetch('/api/categories');
        if (!response.ok) {
            const message = await extractErrorMessage(response, 'Nie udało się pobrać kategorii.');
            showStatusMessage(message, 'danger');
            return;
        }
        const categories = await response.json();
        const select = document.getElementById('categoryFilter');
        if (!select) return;

        categories.forEach(cat => {
            const option = document.createElement('option');
            option.value = cat.id;
            option.textContent = cat.name;
            select.appendChild(option);
        });
    } catch (error) {
        showStatusMessage('Nie udało się połączyć z API podczas pobierania kategorii.', 'danger');
    }
}

async function loadProducts(filters = {}) {
    try {
        const params = new URLSearchParams();
        if (filters.name) params.append('name', filters.name);
        if (filters.category_id) params.append('category_id', filters.category_id);
        if (filters.price) params.append('max_price', filters.price);
        if (filters.status) params.append('status', filters.status);

        const response = await fetch(`/api/products?${params.toString()}`);

        if (response.status === 404) {
            showStatusMessage('Nie znaleziono produktów dla wybranych filtrów.', 'warning');
            return;
        }
        if (!response.ok) {
            const message = await extractErrorMessage(response, 'Nie udało się pobrać produktów.');
            showStatusMessage(message, 'danger');
            return;
        }

        const products = await response.json();
        renderTable(products);
    } catch (error) {
        showStatusMessage('Nie udało się połączyć z API podczas pobierania produktów.', 'danger');
    }
}

function renderTable(products) {
    const tbody = document.querySelector('table tbody');
    if (!tbody) return;
    tbody.textContent = '';

    products.forEach(p => {
        const tr = document.createElement('tr');

        const nameTd = document.createElement('td');
        nameTd.textContent = p.name;
        tr.appendChild(nameTd);

        const categoryTd = document.createElement('td');
        categoryTd.textContent = p.category ? p.category.name : 'Brak';
        tr.appendChild(categoryTd);

        const priceTd = document.createElement('td');
        const parsedPrice = Number.parseFloat(p.price);
        priceTd.textContent = `${Number.isNaN(parsedPrice) ? '0.00' : parsedPrice.toFixed(2)} zł`;
        tr.appendChild(priceTd);

        const availabilityTd = document.createElement('td');
        const badge = document.createElement('span');
        badge.id = `qty-${p.id}`;
        const inStock = p.quantity > 0;
        badge.className = `badge ${inStock ? 'bg-success' : 'bg-danger'}`;
        badge.textContent = inStock ? `${p.quantity} szt.` : 'Brak w magazynie';
        availabilityTd.appendChild(badge);
        tr.appendChild(availabilityTd);

        const actionTd = document.createElement('td');
        const group = document.createElement('div');
        group.className = 'input-group input-group-sm';
        group.style.maxWidth = '130px';

        const button = document.createElement('button');
        button.type = 'button';
        button.id = `btn-${p.id}`;
        button.dataset.productId = String(p.id);
        button.className = 'btn btn-sm btn-outline-primary order-btn';
        button.textContent = 'Zamów';
        button.disabled = !inStock;

        const input = document.createElement('input');
        input.type = 'number';
        input.id = `order-qty-${p.id}`;
        input.dataset.maxQty = String(p.quantity);
        input.min = '1';
        input.max = String(p.quantity);
        input.value = '1';
        input.className = 'form-control form-control-sm order-qty-input';
        input.disabled = !inStock;

        group.appendChild(button);
        group.appendChild(input);
        actionTd.appendChild(group);
        tr.appendChild(actionTd);

        const skuTd = document.createElement('td');
        skuTd.textContent = p.sku || '';
        tr.appendChild(skuTd);

        tbody.appendChild(tr);
    });
}