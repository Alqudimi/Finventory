async function loadBankAccounts() {
    const page = document.getElementById('bank-accounts-page');
    page.innerHTML = `
        <div class="card">
            <div class="card-header">
                <h2><i class="fas fa-university"></i> Bank Accounts</h2>
                <button class="btn btn-primary" onclick="showAddBankAccountModal()">
                    <i class="fas fa-plus"></i> Add Bank Account
                </button>
            </div>
            <div class="table-container">
                <table>
                    <thead>
                        <tr>
                            <th>Account Name</th>
                            <th>Account Number</th>
                            <th>Bank Name</th>
                            <th>Balance</th>
                            <th>Actions</th>
                        </tr>
                    </thead>
                    <tbody id="bank-accounts-tbody">
                        <tr><td colspan="5" class="loading">Loading bank accounts...</td></tr>
                    </tbody>
                </table>
            </div>
        </div>

        <div id="bank-account-modal" class="modal">
            <div class="modal-content">
                <div class="modal-header">
                    <h2 id="bank-account-modal-title">Add Bank Account</h2>
                    <button class="close-modal" onclick="closeModal('bank-account-modal')">&times;</button>
                </div>
                <form id="bank-account-form">
                    <input type="hidden" id="bank-account-id">
                    <div class="form-group">
                        <label>Account Name *</label>
                        <input type="text" id="bank-account-name" required>
                    </div>
                    <div class="grid-2">
                        <div class="form-group">
                            <label>Account Number *</label>
                            <input type="text" id="bank-account-number" required>
                        </div>
                        <div class="form-group">
                            <label>Bank Name *</label>
                            <input type="text" id="bank-name" required>
                        </div>
                    </div>
                    <div class="grid-2">
                        <div class="form-group">
                            <label>Balance *</label>
                            <input type="number" id="bank-balance" required step="0.01">
                        </div>
                        <div class="form-group">
                            <label>Currency</label>
                            <input type="text" id="bank-currency" value="USD">
                        </div>
                    </div>
                    <div class="action-buttons">
                        <button type="submit" class="btn btn-primary">Save Account</button>
                        <button type="button" class="btn btn-secondary" onclick="closeModal('bank-account-modal')">Cancel</button>
                    </div>
                </form>
            </div>
        </div>
    `;

    try {
        const accounts = await apiRequest('/bank-accounts/');
        displayBankAccounts(accounts);
    } catch (error) {
        showAlert('Error loading bank accounts: ' + error.message, 'error');
    }
}

function displayBankAccounts(accounts) {
    const tbody = document.getElementById('bank-accounts-tbody');
    if (accounts.length === 0) {
        tbody.innerHTML = '<tr><td colspan="5" class="empty-state">No bank accounts found</td></tr>';
        return;
    }

    tbody.innerHTML = accounts.map(a => `
        <tr>
            <td>${a.account_name}</td>
            <td>${a.account_number}</td>
            <td>${a.bank_name}</td>
            <td class="text-right">${formatCurrency(a.balance)}</td>
            <td>
                <button class="btn btn-sm btn-danger" onclick="deleteBankAccount(${a.id})">
                    <i class="fas fa-trash"></i>
                </button>
            </td>
        </tr>
    `).join('');
}

function showAddBankAccountModal() {
    document.getElementById('bank-account-modal-title').textContent = 'Add Bank Account';
    document.getElementById('bank-account-form').reset();
    document.getElementById('bank-account-id').value = '';
    showModal('bank-account-modal');
}

document.addEventListener('submit', async function(e) {
    if (e.target.id === 'bank-account-form') {
        e.preventDefault();
        const data = {
            account_name: document.getElementById('bank-account-name').value,
            account_number: document.getElementById('bank-account-number').value,
            bank_name: document.getElementById('bank-name').value,
            balance: parseFloat(document.getElementById('bank-balance').value),
            currency: document.getElementById('bank-currency').value
        };

        try {
            await apiRequest('/bank-accounts/', { method: 'POST', body: JSON.stringify(data) });
            showAlert('Bank account created successfully', 'success');
            closeModal('bank-account-modal');
            loadBankAccounts();
        } catch (error) {
            showAlert('Error: ' + error.message, 'error');
        }
    }
});

async function deleteBankAccount(id) {
    if (!confirm('Are you sure you want to delete this bank account?')) return;
    
    try {
        await apiRequest(`/bank-accounts/${id}`, { method: 'DELETE' });
        showAlert('Bank account deleted successfully', 'success');
        loadBankAccounts();
    } catch (error) {
        showAlert('Error: ' + error.message, 'error');
    }
}

async function loadBudgets() {
    const page = document.getElementById('budgets-page');
    page.innerHTML = `
        <div class="card">
            <div class="card-header">
                <h2><i class="fas fa-calculator"></i> Budget Planning</h2>
                <button class="btn btn-primary" onclick="showAddBudgetModal()">
                    <i class="fas fa-plus"></i> Add Budget
                </button>
            </div>
            <div class="table-container">
                <table>
                    <thead>
                        <tr>
                            <th>Category</th>
                            <th>Period</th>
                            <th>Amount</th>
                            <th>Spent</th>
                            <th>Remaining</th>
                            <th>Actions</th>
                        </tr>
                    </thead>
                    <tbody id="budgets-tbody">
                        <tr><td colspan="6" class="loading">Loading budgets...</td></tr>
                    </tbody>
                </table>
            </div>
        </div>

        <div id="budget-modal" class="modal">
            <div class="modal-content">
                <div class="modal-header">
                    <h2>Add Budget</h2>
                    <button class="close-modal" onclick="closeModal('budget-modal')">&times;</button>
                </div>
                <form id="budget-form">
                    <div class="form-group">
                        <label>Category *</label>
                        <input type="text" id="budget-category" required>
                    </div>
                    <div class="grid-2">
                        <div class="form-group">
                            <label>Period *</label>
                            <select id="budget-period" required>
                                <option value="MONTHLY">Monthly</option>
                                <option value="QUARTERLY">Quarterly</option>
                                <option value="YEARLY">Yearly</option>
                            </select>
                        </div>
                        <div class="form-group">
                            <label>Amount *</label>
                            <input type="number" id="budget-amount" required min="0" step="0.01">
                        </div>
                    </div>
                    <div class="grid-2">
                        <div class="form-group">
                            <label>Start Date *</label>
                            <input type="date" id="budget-start-date" required>
                        </div>
                        <div class="form-group">
                            <label>End Date *</label>
                            <input type="date" id="budget-end-date" required>
                        </div>
                    </div>
                    <div class="action-buttons">
                        <button type="submit" class="btn btn-primary">Save Budget</button>
                        <button type="button" class="btn btn-secondary" onclick="closeModal('budget-modal')">Cancel</button>
                    </div>
                </form>
            </div>
        </div>
    `;

    try {
        const budgets = await apiRequest('/budgets/');
        displayBudgets(budgets);
    } catch (error) {
        showAlert('Error loading budgets: ' + error.message, 'error');
    }
}

function displayBudgets(budgets) {
    const tbody = document.getElementById('budgets-tbody');
    if (budgets.length === 0) {
        tbody.innerHTML = '<tr><td colspan="6" class="empty-state">No budgets found</td></tr>';
        return;
    }

    tbody.innerHTML = budgets.map(b => {
        const spent = b.spent || 0;
        const remaining = b.amount - spent;
        return `
        <tr>
            <td>${b.category}</td>
            <td>${b.period}</td>
            <td class="text-right">${formatCurrency(b.amount)}</td>
            <td class="text-right">${formatCurrency(spent)}</td>
            <td class="text-right ${remaining < 0 ? 'text-danger' : ''}">${formatCurrency(remaining)}</td>
            <td>
                <button class="btn btn-sm btn-danger" onclick="deleteBudget(${b.id})">
                    <i class="fas fa-trash"></i>
                </button>
            </td>
        </tr>
    `}).join('');
}

function showAddBudgetModal() {
    document.getElementById('budget-form').reset();
    const today = new Date();
    document.getElementById('budget-start-date').valueAsDate = today;
    const endDate = new Date(today);
    endDate.setMonth(endDate.getMonth() + 1);
    document.getElementById('budget-end-date').valueAsDate = endDate;
    showModal('budget-modal');
}

document.addEventListener('submit', async function(e) {
    if (e.target.id === 'budget-form') {
        e.preventDefault();
        const data = {
            category: document.getElementById('budget-category').value,
            period: document.getElementById('budget-period').value,
            amount: parseFloat(document.getElementById('budget-amount').value),
            start_date: document.getElementById('budget-start-date').value,
            end_date: document.getElementById('budget-end-date').value
        };

        try {
            await apiRequest('/budgets/', { method: 'POST', body: JSON.stringify(data) });
            showAlert('Budget created successfully', 'success');
            closeModal('budget-modal');
            loadBudgets();
        } catch (error) {
            showAlert('Error: ' + error.message, 'error');
        }
    }
});

async function deleteBudget(id) {
    if (!confirm('Are you sure you want to delete this budget?')) return;
    
    try {
        await apiRequest(`/budgets/${id}`, { method: 'DELETE' });
        showAlert('Budget deleted successfully', 'success');
        loadBudgets();
    } catch (error) {
        showAlert('Error: ' + error.message, 'error');
    }
}

async function loadAssets() {
    const page = document.getElementById('assets-page');
    page.innerHTML = `
        <div class="card">
            <div class="card-header">
                <h2><i class="fas fa-building"></i> Fixed Assets</h2>
                <button class="btn btn-primary" onclick="showAddAssetModal()">
                    <i class="fas fa-plus"></i> Add Asset
                </button>
            </div>
            <div class="table-container">
                <table>
                    <thead>
                        <tr>
                            <th>Name</th>
                            <th>Category</th>
                            <th>Purchase Price</th>
                            <th>Current Value</th>
                            <th>Purchase Date</th>
                            <th>Status</th>
                            <th>Actions</th>
                        </tr>
                    </thead>
                    <tbody id="assets-tbody">
                        <tr><td colspan="7" class="loading">Loading assets...</td></tr>
                    </tbody>
                </table>
            </div>
        </div>

        <div id="asset-modal" class="modal">
            <div class="modal-content">
                <div class="modal-header">
                    <h2>Add Fixed Asset</h2>
                    <button class="close-modal" onclick="closeModal('asset-modal')">&times;</button>
                </div>
                <form id="asset-form">
                    <div class="form-group">
                        <label>Asset Name *</label>
                        <input type="text" id="asset-name" required>
                    </div>
                    <div class="grid-2">
                        <div class="form-group">
                            <label>Category *</label>
                            <input type="text" id="asset-category" required>
                        </div>
                        <div class="form-group">
                            <label>Purchase Date *</label>
                            <input type="date" id="asset-purchase-date" required>
                        </div>
                    </div>
                    <div class="grid-2">
                        <div class="form-group">
                            <label>Purchase Price *</label>
                            <input type="number" id="asset-purchase-price" required min="0" step="0.01">
                        </div>
                        <div class="form-group">
                            <label>Current Value *</label>
                            <input type="number" id="asset-current-value" required min="0" step="0.01">
                        </div>
                    </div>
                    <div class="form-group">
                        <label>Depreciation Rate (%/year)</label>
                        <input type="number" id="asset-depreciation" min="0" step="0.01">
                    </div>
                    <div class="action-buttons">
                        <button type="submit" class="btn btn-primary">Save Asset</button>
                        <button type="button" class="btn btn-secondary" onclick="closeModal('asset-modal')">Cancel</button>
                    </div>
                </form>
            </div>
        </div>
    `;

    try {
        const assets = await apiRequest('/assets/');
        displayAssets(assets);
    } catch (error) {
        showAlert('Error loading assets: ' + error.message, 'error');
    }
}

function displayAssets(assets) {
    const tbody = document.getElementById('assets-tbody');
    if (assets.length === 0) {
        tbody.innerHTML = '<tr><td colspan="7" class="empty-state">No assets found</td></tr>';
        return;
    }

    tbody.innerHTML = assets.map(a => `
        <tr>
            <td>${a.name}</td>
            <td>${a.category}</td>
            <td class="text-right">${formatCurrency(a.purchase_price)}</td>
            <td class="text-right">${formatCurrency(a.current_value)}</td>
            <td>${formatDate(a.purchase_date)}</td>
            <td><span class="badge badge-${a.status === 'ACTIVE' ? 'success' : 'danger'}">${a.status}</span></td>
            <td>
                <button class="btn btn-sm btn-danger" onclick="deleteAsset(${a.id})">
                    <i class="fas fa-trash"></i>
                </button>
            </td>
        </tr>
    `).join('');
}

function showAddAssetModal() {
    document.getElementById('asset-form').reset();
    document.getElementById('asset-purchase-date').valueAsDate = new Date();
    showModal('asset-modal');
}

document.addEventListener('submit', async function(e) {
    if (e.target.id === 'asset-form') {
        e.preventDefault();
        const data = {
            name: document.getElementById('asset-name').value,
            category: document.getElementById('asset-category').value,
            purchase_date: document.getElementById('asset-purchase-date').value,
            purchase_price: parseFloat(document.getElementById('asset-purchase-price').value),
            current_value: parseFloat(document.getElementById('asset-current-value').value),
            depreciation_rate: parseFloat(document.getElementById('asset-depreciation').value) || 0
        };

        try {
            await apiRequest('/assets/', { method: 'POST', body: JSON.stringify(data) });
            showAlert('Asset created successfully', 'success');
            closeModal('asset-modal');
            loadAssets();
        } catch (error) {
            showAlert('Error: ' + error.message, 'error');
        }
    }
});

async function deleteAsset(id) {
    if (!confirm('Are you sure you want to delete this asset?')) return;
    
    try {
        await apiRequest(`/assets/${id}`, { method: 'DELETE' });
        showAlert('Asset deleted successfully', 'success');
        loadAssets();
    } catch (error) {
        showAlert('Error: ' + error.message, 'error');
    }
}

async function loadWarehouses() {
    const page = document.getElementById('warehouses-page');
    page.innerHTML = `
        <div class="card">
            <div class="card-header">
                <h2><i class="fas fa-warehouse"></i> Warehouse Management</h2>
                <button class="btn btn-primary" onclick="showAddWarehouseModal()">
                    <i class="fas fa-plus"></i> Add Warehouse
                </button>
            </div>
            <div class="table-container">
                <table>
                    <thead>
                        <tr>
                            <th>Name</th>
                            <th>Location</th>
                            <th>Capacity</th>
                            <th>Manager</th>
                            <th>Actions</th>
                        </tr>
                    </thead>
                    <tbody id="warehouses-tbody">
                        <tr><td colspan="5" class="loading">Loading warehouses...</td></tr>
                    </tbody>
                </table>
            </div>
        </div>

        <div id="warehouse-modal" class="modal">
            <div class="modal-content">
                <div class="modal-header">
                    <h2>Add Warehouse</h2>
                    <button class="close-modal" onclick="closeModal('warehouse-modal')">&times;</button>
                </div>
                <form id="warehouse-form">
                    <div class="form-group">
                        <label>Warehouse Name *</label>
                        <input type="text" id="warehouse-name" required>
                    </div>
                    <div class="form-group">
                        <label>Location *</label>
                        <input type="text" id="warehouse-location" required>
                    </div>
                    <div class="grid-2">
                        <div class="form-group">
                            <label>Capacity</label>
                            <input type="number" id="warehouse-capacity" min="0">
                        </div>
                        <div class="form-group">
                            <label>Manager Name</label>
                            <input type="text" id="warehouse-manager">
                        </div>
                    </div>
                    <div class="action-buttons">
                        <button type="submit" class="btn btn-primary">Save Warehouse</button>
                        <button type="button" class="btn btn-secondary" onclick="closeModal('warehouse-modal')">Cancel</button>
                    </div>
                </form>
            </div>
        </div>
    `;

    try {
        const warehouses = await apiRequest('/warehouses/');
        displayWarehouses(warehouses);
    } catch (error) {
        showAlert('Error loading warehouses: ' + error.message, 'error');
    }
}

function displayWarehouses(warehouses) {
    const tbody = document.getElementById('warehouses-tbody');
    if (warehouses.length === 0) {
        tbody.innerHTML = '<tr><td colspan="5" class="empty-state">No warehouses found</td></tr>';
        return;
    }

    tbody.innerHTML = warehouses.map(w => `
        <tr>
            <td>${w.name}</td>
            <td>${w.location}</td>
            <td>${w.capacity || '-'}</td>
            <td>${w.manager_name || '-'}</td>
            <td>
                <button class="btn btn-sm btn-danger" onclick="deleteWarehouse(${w.id})">
                    <i class="fas fa-trash"></i>
                </button>
            </td>
        </tr>
    `).join('');
}

function showAddWarehouseModal() {
    document.getElementById('warehouse-form').reset();
    showModal('warehouse-modal');
}

document.addEventListener('submit', async function(e) {
    if (e.target.id === 'warehouse-form') {
        e.preventDefault();
        const data = {
            name: document.getElementById('warehouse-name').value,
            location: document.getElementById('warehouse-location').value,
            capacity: parseInt(document.getElementById('warehouse-capacity').value) || null,
            manager_name: document.getElementById('warehouse-manager').value
        };

        try {
            await apiRequest('/warehouses/', { method: 'POST', body: JSON.stringify(data) });
            showAlert('Warehouse created successfully', 'success');
            closeModal('warehouse-modal');
            loadWarehouses();
        } catch (error) {
            showAlert('Error: ' + error.message, 'error');
        }
    }
});

async function deleteWarehouse(id) {
    if (!confirm('Are you sure you want to delete this warehouse?')) return;
    
    try {
        await apiRequest(`/warehouses/${id}`, { method: 'DELETE' });
        showAlert('Warehouse deleted successfully', 'success');
        loadWarehouses();
    } catch (error) {
        showAlert('Error: ' + error.message, 'error');
    }
}
