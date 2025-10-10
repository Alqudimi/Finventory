async function loadTaxes() {
    const page = document.getElementById('taxes-page');
    page.innerHTML = `
        <div class="card">
            <div class="card-header">
                <h2><i class="fas fa-percentage"></i> Tax Configuration</h2>
                <button class="btn btn-primary" onclick="showAddTaxModal()">
                    <i class="fas fa-plus"></i> Add Tax Rate
                </button>
            </div>
            <div class="table-container">
                <table>
                    <thead>
                        <tr>
                            <th>Name</th>
                            <th>Rate (%)</th>
                            <th>Description</th>
                            <th>Actions</th>
                        </tr>
                    </thead>
                    <tbody id="taxes-tbody">
                        <tr><td colspan="4" class="loading">Loading taxes...</td></tr>
                    </tbody>
                </table>
            </div>
        </div>

        <div id="tax-modal" class="modal">
            <div class="modal-content">
                <div class="modal-header">
                    <h2 id="tax-modal-title">Add Tax Rate</h2>
                    <button class="close-modal" onclick="closeModal('tax-modal')">&times;</button>
                </div>
                <form id="tax-form">
                    <input type="hidden" id="tax-id">
                    <div class="form-group">
                        <label>Tax Name *</label>
                        <input type="text" id="tax-name" required>
                    </div>
                    <div class="form-group">
                        <label>Rate (%) *</label>
                        <input type="number" id="tax-rate" required min="0" step="0.01">
                    </div>
                    <div class="form-group">
                        <label>Description</label>
                        <textarea id="tax-description" rows="2"></textarea>
                    </div>
                    <div class="action-buttons">
                        <button type="submit" class="btn btn-primary">Save Tax</button>
                        <button type="button" class="btn btn-secondary" onclick="closeModal('tax-modal')">Cancel</button>
                    </div>
                </form>
            </div>
        </div>
    `;

    try {
        const taxes = await apiRequest('/taxes/');
        displayTaxes(taxes);
    } catch (error) {
        showAlert('Error loading taxes: ' + error.message, 'error');
    }
}

function displayTaxes(taxes) {
    const tbody = document.getElementById('taxes-tbody');
    if (taxes.length === 0) {
        tbody.innerHTML = '<tr><td colspan="4" class="empty-state">No tax rates configured</td></tr>';
        return;
    }

    tbody.innerHTML = taxes.map(t => `
        <tr>
            <td>${t.name}</td>
            <td>${t.rate}%</td>
            <td>${t.description || '-'}</td>
            <td>
                <button class="btn btn-sm btn-primary" onclick='editTax(${JSON.stringify(t)})'>
                    <i class="fas fa-edit"></i>
                </button>
                <button class="btn btn-sm btn-danger" onclick="deleteTax(${t.id})">
                    <i class="fas fa-trash"></i>
                </button>
            </td>
        </tr>
    `).join('');
}

function showAddTaxModal() {
    document.getElementById('tax-modal-title').textContent = 'Add Tax Rate';
    document.getElementById('tax-form').reset();
    document.getElementById('tax-id').value = '';
    showModal('tax-modal');
}

function editTax(tax) {
    document.getElementById('tax-modal-title').textContent = 'Edit Tax Rate';
    document.getElementById('tax-id').value = tax.id;
    document.getElementById('tax-name').value = tax.name;
    document.getElementById('tax-rate').value = tax.rate;
    document.getElementById('tax-description').value = tax.description || '';
    showModal('tax-modal');
}

document.addEventListener('submit', async function(e) {
    if (e.target.id === 'tax-form') {
        e.preventDefault();
        const id = document.getElementById('tax-id').value;
        const data = {
            name: document.getElementById('tax-name').value,
            rate: parseFloat(document.getElementById('tax-rate').value),
            description: document.getElementById('tax-description').value
        };

        try {
            if (id) {
                await apiRequest(`/taxes/${id}`, { method: 'PUT', body: JSON.stringify(data) });
                showAlert('Tax updated successfully', 'success');
            } else {
                await apiRequest('/taxes/', { method: 'POST', body: JSON.stringify(data) });
                showAlert('Tax created successfully', 'success');
            }
            closeModal('tax-modal');
            loadTaxes();
        } catch (error) {
            showAlert('Error: ' + error.message, 'error');
        }
    }
});

async function deleteTax(id) {
    if (!confirm('Are you sure you want to delete this tax?')) return;
    
    try {
        await apiRequest(`/taxes/${id}`, { method: 'DELETE' });
        showAlert('Tax deleted successfully', 'success');
        loadTaxes();
    } catch (error) {
        showAlert('Error: ' + error.message, 'error');
    }
}

async function loadCurrencies() {
    const page = document.getElementById('currencies-page');
    page.innerHTML = `
        <div class="card">
            <div class="card-header">
                <h2><i class="fas fa-dollar-sign"></i> Currency Management</h2>
                <button class="btn btn-primary" onclick="showAddCurrencyModal()">
                    <i class="fas fa-plus"></i> Add Currency
                </button>
            </div>
            <div class="table-container">
                <table>
                    <thead>
                        <tr>
                            <th>Code</th>
                            <th>Name</th>
                            <th>Exchange Rate</th>
                            <th>Actions</th>
                        </tr>
                    </thead>
                    <tbody id="currencies-tbody">
                        <tr><td colspan="4" class="loading">Loading currencies...</td></tr>
                    </tbody>
                </table>
            </div>
        </div>

        <div id="currency-modal" class="modal">
            <div class="modal-content">
                <div class="modal-header">
                    <h2 id="currency-modal-title">Add Currency</h2>
                    <button class="close-modal" onclick="closeModal('currency-modal')">&times;</button>
                </div>
                <form id="currency-form">
                    <input type="hidden" id="currency-id">
                    <div class="form-group">
                        <label>Currency Code *</label>
                        <input type="text" id="currency-code" required maxlength="3">
                    </div>
                    <div class="form-group">
                        <label>Currency Name *</label>
                        <input type="text" id="currency-name" required>
                    </div>
                    <div class="form-group">
                        <label>Exchange Rate *</label>
                        <input type="number" id="currency-rate" required min="0" step="0.0001">
                    </div>
                    <div class="action-buttons">
                        <button type="submit" class="btn btn-primary">Save Currency</button>
                        <button type="button" class="btn btn-secondary" onclick="closeModal('currency-modal')">Cancel</button>
                    </div>
                </form>
            </div>
        </div>
    `;

    try {
        const currencies = await apiRequest('/currencies/');
        displayCurrencies(currencies);
    } catch (error) {
        showAlert('Error loading currencies: ' + error.message, 'error');
    }
}

function displayCurrencies(currencies) {
    const tbody = document.getElementById('currencies-tbody');
    if (currencies.length === 0) {
        tbody.innerHTML = '<tr><td colspan="4" class="empty-state">No currencies configured</td></tr>';
        return;
    }

    tbody.innerHTML = currencies.map(c => `
        <tr>
            <td>${c.code}</td>
            <td>${c.name}</td>
            <td>${c.exchange_rate}</td>
            <td>
                <button class="btn btn-sm btn-primary" onclick='editCurrency(${JSON.stringify(c)})'>
                    <i class="fas fa-edit"></i>
                </button>
                <button class="btn btn-sm btn-danger" onclick="deleteCurrency(${c.id})">
                    <i class="fas fa-trash"></i>
                </button>
            </td>
        </tr>
    `).join('');
}

function showAddCurrencyModal() {
    document.getElementById('currency-modal-title').textContent = 'Add Currency';
    document.getElementById('currency-form').reset();
    document.getElementById('currency-id').value = '';
    showModal('currency-modal');
}

function editCurrency(currency) {
    document.getElementById('currency-modal-title').textContent = 'Edit Currency';
    document.getElementById('currency-id').value = currency.id;
    document.getElementById('currency-code').value = currency.code;
    document.getElementById('currency-name').value = currency.name;
    document.getElementById('currency-rate').value = currency.exchange_rate;
    showModal('currency-modal');
}

document.addEventListener('submit', async function(e) {
    if (e.target.id === 'currency-form') {
        e.preventDefault();
        const id = document.getElementById('currency-id').value;
        const data = {
            code: document.getElementById('currency-code').value.toUpperCase(),
            name: document.getElementById('currency-name').value,
            exchange_rate: parseFloat(document.getElementById('currency-rate').value)
        };

        try {
            if (id) {
                await apiRequest(`/currencies/${id}`, { method: 'PUT', body: JSON.stringify(data) });
                showAlert('Currency updated successfully', 'success');
            } else {
                await apiRequest('/currencies/', { method: 'POST', body: JSON.stringify(data) });
                showAlert('Currency created successfully', 'success');
            }
            closeModal('currency-modal');
            loadCurrencies();
        } catch (error) {
            showAlert('Error: ' + error.message, 'error');
        }
    }
});

async function deleteCurrency(id) {
    if (!confirm('Are you sure you want to delete this currency?')) return;
    
    try {
        await apiRequest(`/currencies/${id}`, { method: 'DELETE' });
        showAlert('Currency deleted successfully', 'success');
        loadCurrencies();
    } catch (error) {
        showAlert('Error: ' + error.message, 'error');
    }
}
