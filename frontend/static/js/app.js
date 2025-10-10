let token = localStorage.getItem('token');
let currentUser = null;

document.addEventListener('DOMContentLoaded', () => {
    if (token) {
        loadApp();
    } else {
        showPage('login-page');
    }

    document.getElementById('login-form').addEventListener('submit', handleLogin);
    document.getElementById('logout-btn').addEventListener('click', handleLogout);
    
    document.querySelectorAll('.nav-link').forEach(link => {
        link.addEventListener('click', (e) => {
            e.preventDefault();
            const page = e.target.dataset.page;
            switchSection(page);
        });
    });
});

function showLoading() {
    document.getElementById('loading').classList.add('active');
}

function hideLoading() {
    document.getElementById('loading').classList.remove('active');
}

function showPage(pageId) {
    document.querySelectorAll('.page').forEach(page => page.classList.remove('active'));
    document.getElementById(pageId).classList.add('active');
}

async function handleLogin(e) {
    e.preventDefault();
    showLoading();
    
    const username = document.getElementById('username').value;
    const password = document.getElementById('password').value;
    
    const formData = new FormData();
    formData.append('username', username);
    formData.append('password', password);
    
    try {
        const response = await fetch('/api/auth/login', {
            method: 'POST',
            body: formData
        });
        
        if (response.ok) {
            const data = await response.json();
            token = data.access_token;
            currentUser = data.user;
            localStorage.setItem('token', token);
            localStorage.setItem('user', JSON.stringify(currentUser));
            loadApp();
        } else {
            alert('Login failed. Please check your credentials.');
        }
    } catch (error) {
        alert('Login error: ' + error.message);
    } finally {
        hideLoading();
    }
}

function handleLogout() {
    token = null;
    currentUser = null;
    localStorage.removeItem('token');
    localStorage.removeItem('user');
    showPage('login-page');
}

function loadApp() {
    currentUser = JSON.parse(localStorage.getItem('user'));
    document.getElementById('user-name').textContent = currentUser.full_name;
    showPage('app-page');
    loadDashboard();
}

function switchSection(section) {
    document.querySelectorAll('.content-section').forEach(sec => sec.classList.remove('active'));
    document.getElementById(`${section}-section`).classList.add('active');
    
    document.querySelectorAll('.nav-link').forEach(link => link.classList.remove('active'));
    document.querySelector(`[data-page="${section}"]`).classList.add('active');
    
    switch(section) {
        case 'dashboard':
            loadDashboard();
            break;
        case 'products':
            loadProducts();
            break;
        case 'customers':
            loadCustomers();
            break;
        case 'suppliers':
            loadSuppliers();
            break;
        case 'transactions':
            loadTransactions();
            break;
        case 'invoices':
            loadInvoices();
            break;
        case 'purchases':
            loadPurchases();
            break;
    }
}

async function apiRequest(url, options = {}) {
    const defaultOptions = {
        headers: {
            'Authorization': `Bearer ${token}`,
            'Content-Type': 'application/json'
        }
    };
    
    const response = await fetch(url, { ...defaultOptions, ...options });
    if (response.status === 401) {
        handleLogout();
        throw new Error('Unauthorized');
    }
    return response;
}

async function loadDashboard() {
    showLoading();
    try {
        const response = await apiRequest('/api/dashboard/metrics');
        const data = await response.json();
        
        document.getElementById('total-sales').textContent = `$${data.total_sales.toFixed(2)}`;
        document.getElementById('total-expenses').textContent = `$${data.total_expenses.toFixed(2)}`;
        document.getElementById('total-profit').textContent = `$${data.total_profit.toFixed(2)}`;
        document.getElementById('stock-value').textContent = `$${data.stock_value.toFixed(2)}`;
        
        renderSalesChart(data);
        renderRecentTransactions(data.recent_transactions);
    } catch (error) {
        console.error('Error loading dashboard:', error);
    } finally {
        hideLoading();
    }
}

function renderSalesChart(data) {
    const ctx = document.getElementById('salesChart').getContext('2d');
    new Chart(ctx, {
        type: 'bar',
        data: {
            labels: ['Sales', 'Expenses', 'Profit'],
            datasets: [{
                label: 'Amount ($)',
                data: [data.total_sales, data.total_expenses, data.total_profit],
                backgroundColor: [
                    'rgba(20, 184, 166, 0.8)',
                    'rgba(251, 113, 133, 0.8)',
                    'rgba(245, 158, 11, 0.8)'
                ],
                borderRadius: 10
            }]
        },
        options: {
            responsive: true,
            plugins: {
                legend: {
                    display: false
                }
            }
        }
    });
}

function renderRecentTransactions(transactions) {
    const container = document.getElementById('recent-transactions');
    container.innerHTML = transactions.map(t => `
        <div class="transaction-item ${t.type}">
            <strong>${t.type === 'income' ? '+' : '-'}$${t.amount.toFixed(2)}</strong>
            <p>${t.description || 'No description'}</p>
            <small>${new Date(t.transaction_date).toLocaleDateString()}</small>
        </div>
    `).join('');
}

async function loadProducts() {
    showLoading();
    try {
        const response = await apiRequest('/api/products/');
        const products = await response.json();
        
        const tbody = document.querySelector('#products-table tbody');
        tbody.innerHTML = products.map(p => `
            <tr>
                <td>${p.sku}</td>
                <td>${p.name}</td>
                <td>${p.category || 'N/A'}</td>
                <td><span class="${p.quantity <= p.reorder_level ? 'badge badge-danger' : ''}">${p.quantity}</span></td>
                <td>$${p.unit_price.toFixed(2)}</td>
                <td>$${(p.quantity * p.cost_price).toFixed(2)}</td>
                <td>
                    <button class="action-btn edit" onclick="editProduct(${p.id})">Edit</button>
                    <button class="action-btn delete" onclick="deleteProduct(${p.id})">Delete</button>
                </td>
            </tr>
        `).join('');
    } catch (error) {
        console.error('Error loading products:', error);
    } finally {
        hideLoading();
    }
}

async function loadCustomers() {
    showLoading();
    try {
        const response = await apiRequest('/api/customers/');
        const customers = await response.json();
        
        const tbody = document.querySelector('#customers-table tbody');
        tbody.innerHTML = customers.map(c => `
            <tr>
                <td>${c.name}</td>
                <td>${c.email || 'N/A'}</td>
                <td>${c.phone || 'N/A'}</td>
                <td>${c.company || 'N/A'}</td>
                <td>
                    <button class="action-btn edit" onclick="editCustomer(${c.id})">Edit</button>
                    <button class="action-btn delete" onclick="deleteCustomer(${c.id})">Delete</button>
                </td>
            </tr>
        `).join('');
    } catch (error) {
        console.error('Error loading customers:', error);
    } finally {
        hideLoading();
    }
}

async function loadSuppliers() {
    showLoading();
    try {
        const response = await apiRequest('/api/suppliers/');
        const suppliers = await response.json();
        
        const tbody = document.querySelector('#suppliers-table tbody');
        tbody.innerHTML = suppliers.map(s => `
            <tr>
                <td>${s.name}</td>
                <td>${s.email || 'N/A'}</td>
                <td>${s.phone || 'N/A'}</td>
                <td>${s.company || 'N/A'}</td>
                <td>
                    <button class="action-btn edit" onclick="editSupplier(${s.id})">Edit</button>
                    <button class="action-btn delete" onclick="deleteSupplier(${s.id})">Delete</button>
                </td>
            </tr>
        `).join('');
    } catch (error) {
        console.error('Error loading suppliers:', error);
    } finally {
        hideLoading();
    }
}

async function loadTransactions() {
    showLoading();
    try {
        const response = await apiRequest('/api/transactions/');
        const transactions = await response.json();
        
        const tbody = document.querySelector('#transactions-table tbody');
        tbody.innerHTML = transactions.map(t => `
            <tr>
                <td>${new Date(t.transaction_date).toLocaleDateString()}</td>
                <td><span class="badge badge-${t.type}">${t.type}</span></td>
                <td>${t.category || 'N/A'}</td>
                <td>$${t.amount.toFixed(2)}</td>
                <td>${t.description || 'N/A'}</td>
                <td>
                    <button class="action-btn delete" onclick="deleteTransaction(${t.id})">Delete</button>
                </td>
            </tr>
        `).join('');
    } catch (error) {
        console.error('Error loading transactions:', error);
    } finally {
        hideLoading();
    }
}

async function loadInvoices() {
    showLoading();
    try {
        const response = await apiRequest('/api/invoices/');
        const invoices = await response.json();
        
        const tbody = document.querySelector('#invoices-table tbody');
        tbody.innerHTML = invoices.map(i => `
            <tr>
                <td>${i.invoice_number}</td>
                <td>Customer #${i.customer_id}</td>
                <td>${new Date(i.invoice_date).toLocaleDateString()}</td>
                <td>$${i.total.toFixed(2)}</td>
                <td><span class="badge badge-${i.status === 'paid' ? 'success' : 'warning'}">${i.status}</span></td>
                <td>
                    <button class="action-btn delete" onclick="deleteInvoice(${i.id})">Delete</button>
                </td>
            </tr>
        `).join('');
    } catch (error) {
        console.error('Error loading invoices:', error);
    } finally {
        hideLoading();
    }
}

async function loadPurchases() {
    showLoading();
    try {
        const response = await apiRequest('/api/purchases/');
        const purchases = await response.json();
        
        const tbody = document.querySelector('#purchases-table tbody');
        tbody.innerHTML = purchases.map(p => `
            <tr>
                <td>${p.purchase_number}</td>
                <td>Supplier #${p.supplier_id}</td>
                <td>${new Date(p.purchase_date).toLocaleDateString()}</td>
                <td>$${p.total.toFixed(2)}</td>
                <td><span class="badge badge-${p.status === 'received' ? 'success' : 'warning'}">${p.status}</span></td>
                <td>
                    <button class="action-btn delete" onclick="deletePurchase(${p.id})">Delete</button>
                </td>
            </tr>
        `).join('');
    } catch (error) {
        console.error('Error loading purchases:', error);
    } finally {
        hideLoading();
    }
}

function showProductModal() {
    const modalBody = document.getElementById('modal-body');
    modalBody.innerHTML = `
        <h2>Add Product</h2>
        <form id="product-form">
            <div class="form-group">
                <label>Name</label>
                <input type="text" name="name" required>
            </div>
            <div class="form-group">
                <label>SKU</label>
                <input type="text" name="sku" required>
            </div>
            <div class="form-group">
                <label>Category</label>
                <input type="text" name="category">
            </div>
            <div class="form-group">
                <label>Unit Price</label>
                <input type="number" step="0.01" name="unit_price" required>
            </div>
            <div class="form-group">
                <label>Cost Price</label>
                <input type="number" step="0.01" name="cost_price" required>
            </div>
            <div class="form-group">
                <label>Quantity</label>
                <input type="number" name="quantity" value="0" required>
            </div>
            <button type="submit" class="btn btn-primary btn-block">Add Product</button>
        </form>
    `;
    
    document.getElementById('product-form').addEventListener('submit', async (e) => {
        e.preventDefault();
        const formData = new FormData(e.target);
        const data = Object.fromEntries(formData);
        
        try {
            await apiRequest('/api/products/', {
                method: 'POST',
                body: JSON.stringify(data)
            });
            closeModal();
            loadProducts();
        } catch (error) {
            alert('Error adding product: ' + error.message);
        }
    });
    
    document.getElementById('modal').classList.add('active');
}

function showCustomerModal() {
    const modalBody = document.getElementById('modal-body');
    modalBody.innerHTML = `
        <h2>Add Customer</h2>
        <form id="customer-form">
            <div class="form-group">
                <label>Name</label>
                <input type="text" name="name" required>
            </div>
            <div class="form-group">
                <label>Email</label>
                <input type="email" name="email">
            </div>
            <div class="form-group">
                <label>Phone</label>
                <input type="tel" name="phone">
            </div>
            <div class="form-group">
                <label>Company</label>
                <input type="text" name="company">
            </div>
            <button type="submit" class="btn btn-primary btn-block">Add Customer</button>
        </form>
    `;
    
    document.getElementById('customer-form').addEventListener('submit', async (e) => {
        e.preventDefault();
        const formData = new FormData(e.target);
        const data = Object.fromEntries(formData);
        
        try {
            await apiRequest('/api/customers/', {
                method: 'POST',
                body: JSON.stringify(data)
            });
            closeModal();
            loadCustomers();
        } catch (error) {
            alert('Error adding customer: ' + error.message);
        }
    });
    
    document.getElementById('modal').classList.add('active');
}

function showSupplierModal() {
    const modalBody = document.getElementById('modal-body');
    modalBody.innerHTML = `
        <h2>Add Supplier</h2>
        <form id="supplier-form">
            <div class="form-group">
                <label>Name</label>
                <input type="text" name="name" required>
            </div>
            <div class="form-group">
                <label>Email</label>
                <input type="email" name="email">
            </div>
            <div class="form-group">
                <label>Phone</label>
                <input type="tel" name="phone">
            </div>
            <div class="form-group">
                <label>Company</label>
                <input type="text" name="company">
            </div>
            <button type="submit" class="btn btn-primary btn-block">Add Supplier</button>
        </form>
    `;
    
    document.getElementById('supplier-form').addEventListener('submit', async (e) => {
        e.preventDefault();
        const formData = new FormData(e.target);
        const data = Object.fromEntries(formData);
        
        try {
            await apiRequest('/api/suppliers/', {
                method: 'POST',
                body: JSON.stringify(data)
            });
            closeModal();
            loadSuppliers();
        } catch (error) {
            alert('Error adding supplier: ' + error.message);
        }
    });
    
    document.getElementById('modal').classList.add('active');
}

function showTransactionModal() {
    const modalBody = document.getElementById('modal-body');
    modalBody.innerHTML = `
        <h2>Add Transaction</h2>
        <form id="transaction-form">
            <div class="form-group">
                <label>Type</label>
                <select name="type" required>
                    <option value="income">Income</option>
                    <option value="expense">Expense</option>
                </select>
            </div>
            <div class="form-group">
                <label>Amount</label>
                <input type="number" step="0.01" name="amount" required>
            </div>
            <div class="form-group">
                <label>Category</label>
                <input type="text" name="category">
            </div>
            <div class="form-group">
                <label>Description</label>
                <textarea name="description" rows="3"></textarea>
            </div>
            <div class="form-group">
                <label>Date</label>
                <input type="datetime-local" name="transaction_date" required>
            </div>
            <button type="submit" class="btn btn-primary btn-block">Add Transaction</button>
        </form>
    `;
    
    document.getElementById('transaction-form').addEventListener('submit', async (e) => {
        e.preventDefault();
        const formData = new FormData(e.target);
        const data = Object.fromEntries(formData);
        
        try {
            await apiRequest('/api/transactions/', {
                method: 'POST',
                body: JSON.stringify(data)
            });
            closeModal();
            loadTransactions();
        } catch (error) {
            alert('Error adding transaction: ' + error.message);
        }
    });
    
    document.getElementById('modal').classList.add('active');
}

function showInvoiceModal() {
    alert('Invoice creation requires selecting products and customers. This is a simplified demo.');
}

function showPurchaseModal() {
    alert('Purchase creation requires selecting products and suppliers. This is a simplified demo.');
}

function closeModal() {
    document.getElementById('modal').classList.remove('active');
}

async function deleteProduct(id) {
    if (confirm('Are you sure you want to delete this product?')) {
        try {
            await apiRequest(`/api/products/${id}`, { method: 'DELETE' });
            loadProducts();
        } catch (error) {
            alert('Error deleting product');
        }
    }
}

async function deleteCustomer(id) {
    if (confirm('Are you sure you want to delete this customer?')) {
        try {
            await apiRequest(`/api/customers/${id}`, { method: 'DELETE' });
            loadCustomers();
        } catch (error) {
            alert('Error deleting customer');
        }
    }
}

async function deleteSupplier(id) {
    if (confirm('Are you sure you want to delete this supplier?')) {
        try {
            await apiRequest(`/api/suppliers/${id}`, { method: 'DELETE' });
            loadSuppliers();
        } catch (error) {
            alert('Error deleting supplier');
        }
    }
}

async function deleteTransaction(id) {
    if (confirm('Are you sure you want to delete this transaction?')) {
        try {
            await apiRequest(`/api/transactions/${id}`, { method: 'DELETE' });
            loadTransactions();
        } catch (error) {
            alert('Error deleting transaction');
        }
    }
}

async function deleteInvoice(id) {
    if (confirm('Are you sure you want to delete this invoice?')) {
        try {
            await apiRequest(`/api/invoices/${id}`, { method: 'DELETE' });
            loadInvoices();
        } catch (error) {
            alert('Error deleting invoice');
        }
    }
}

async function deletePurchase(id) {
    if (confirm('Are you sure you want to delete this purchase?')) {
        try {
            await apiRequest(`/api/purchases/${id}`, { method: 'DELETE' });
            loadPurchases();
        } catch (error) {
            alert('Error deleting purchase');
        }
    }
}

function editProduct(id) {
    alert('Edit functionality coming soon!');
}

function editCustomer(id) {
    alert('Edit functionality coming soon!');
}

function editSupplier(id) {
    alert('Edit functionality coming soon!');
}

async function exportReport(type) {
    showLoading();
    try {
        let url;
        switch(type) {
            case 'sales':
                url = '/api/reports/sales/csv';
                break;
            case 'expenses':
                url = '/api/reports/expenses/csv';
                break;
            case 'inventory':
                url = '/api/reports/inventory/csv';
                break;
            case 'profit-loss':
                url = '/api/reports/profit-loss/pdf';
                break;
        }
        
        const response = await apiRequest(url);
        const blob = await response.blob();
        const downloadUrl = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = downloadUrl;
        a.download = `${type}_report.${type === 'profit-loss' ? 'pdf' : 'csv'}`;
        document.body.appendChild(a);
        a.click();
        a.remove();
    } catch (error) {
        alert('Error exporting report: ' + error.message);
    } finally {
        hideLoading();
    }
}
