let invoiceItems = [];
let allProducts = [];
let allCustomers = [];

async function loadInvoices() {
    const page = document.getElementById('invoices-page');
    page.innerHTML = `
        <div class="card">
            <div class="card-header">
                <h2><i class="fas fa-file-invoice"></i> Invoice Management</h2>
                <button class="btn btn-primary" onclick="showAddInvoiceModal()">
                    <i class="fas fa-plus"></i> Create Invoice
                </button>
            </div>
            <div class="table-container">
                <table>
                    <thead>
                        <tr>
                            <th>Invoice #</th>
                            <th>Customer</th>
                            <th>Date</th>
                            <th>Due Date</th>
                            <th>Total</th>
                            <th>Status</th>
                            <th>Actions</th>
                        </tr>
                    </thead>
                    <tbody id="invoices-tbody">
                        <tr><td colspan="7" class="loading">Loading invoices...</td></tr>
                    </tbody>
                </table>
            </div>
        </div>

        <div id="invoice-modal" class="modal">
            <div class="modal-content">
                <div class="modal-header">
                    <h2 id="invoice-modal-title">Create Invoice</h2>
                    <button class="close-modal" onclick="closeModal('invoice-modal')">&times;</button>
                </div>
                <form id="invoice-form">
                    <div class="grid-2">
                        <div class="form-group">
                            <label>Customer *</label>
                            <select id="invoice-customer" required></select>
                        </div>
                        <div class="form-group">
                            <label>Invoice Date *</label>
                            <input type="date" id="invoice-date" required>
                        </div>
                    </div>
                    <div class="grid-2">
                        <div class="form-group">
                            <label>Due Date *</label>
                            <input type="date" id="invoice-due-date" required>
                        </div>
                        <div class="form-group">
                            <label>Tax</label>
                            <input type="number" id="invoice-tax" min="0" step="0.01" value="0">
                        </div>
                    </div>
                    <div class="form-group">
                        <label>Discount</label>
                        <input type="number" id="invoice-discount" min="0" step="0.01" value="0">
                    </div>
                    
                    <h3>Invoice Items</h3>
                    <div class="flex-between mb-20">
                        <select id="item-product">
                            <option value="">Select Product</option>
                        </select>
                        <input type="number" id="item-quantity" placeholder="Quantity" min="1" style="width: 120px;">
                        <button type="button" class="btn btn-secondary" onclick="addInvoiceItem()">
                            <i class="fas fa-plus"></i> Add Item
                        </button>
                    </div>
                    <div class="table-container">
                        <table>
                            <thead>
                                <tr>
                                    <th>Product</th>
                                    <th>Quantity</th>
                                    <th>Price</th>
                                    <th>Total</th>
                                    <th>Action</th>
                                </tr>
                            </thead>
                            <tbody id="invoice-items-tbody"></tbody>
                        </table>
                    </div>
                    <div class="text-right">
                        <h3>Total: <span id="invoice-total">$0.00</span></h3>
                    </div>
                    <div class="form-group">
                        <label>Notes</label>
                        <textarea id="invoice-notes" rows="2"></textarea>
                    </div>
                    <div class="action-buttons">
                        <button type="submit" class="btn btn-primary">Create Invoice</button>
                        <button type="button" class="btn btn-secondary" onclick="closeModal('invoice-modal')">Cancel</button>
                    </div>
                </form>
            </div>
        </div>
    `;

    try {
        const invoices = await apiRequest('/invoices/');
        const customers = await apiRequest('/customers/');
        displayInvoices(invoices, customers);
    } catch (error) {
        showAlert('Error loading invoices: ' + error.message, 'error');
    }
}

function displayInvoices(invoices, customers) {
    const tbody = document.getElementById('invoices-tbody');
    if (invoices.length === 0) {
        tbody.innerHTML = '<tr><td colspan="7" class="empty-state">No invoices found</td></tr>';
        return;
    }

    const customerMap = {};
    customers.forEach(c => customerMap[c.id] = c.name);

    tbody.innerHTML = invoices.map(inv => `
        <tr>
            <td>${inv.invoice_number}</td>
            <td>${customerMap[inv.customer_id] || '-'}</td>
            <td>${formatDate(inv.invoice_date)}</td>
            <td>${formatDate(inv.due_date)}</td>
            <td class="text-right">${formatCurrency(inv.total)}</td>
            <td><span class="badge badge-${getStatusClass(inv.status)}">${inv.status}</span></td>
            <td>
                <button class="btn btn-sm btn-primary" onclick="showAISummary(${inv.id})" title="AI Summary">
                    <i class="fas fa-robot"></i>
                </button>
                <button class="btn btn-sm btn-danger" onclick="deleteInvoice(${inv.id})">
                    <i class="fas fa-trash"></i>
                </button>
            </td>
        </tr>
    `).join('');
}

async function showAddInvoiceModal() {
    invoiceItems = [];
    document.getElementById('invoice-form').reset();
    document.getElementById('invoice-date').valueAsDate = new Date();
    const dueDate = new Date();
    dueDate.setDate(dueDate.getDate() + 30);
    document.getElementById('invoice-due-date').valueAsDate = dueDate;

    try {
        allCustomers = await apiRequest('/customers/');
        allProducts = await apiRequest('/products/');

        const customerSelect = document.getElementById('invoice-customer');
        customerSelect.innerHTML = '<option value="">Select Customer</option>' +
            allCustomers.map(c => `<option value="${c.id}">${c.name}</option>`).join('');

        const productSelect = document.getElementById('item-product');
        productSelect.innerHTML = '<option value="">Select Product</option>' +
            allProducts.map(p => `<option value="${p.id}">${p.name} - ${formatCurrency(p.unit_price)}</option>`).join('');

        updateInvoiceItemsTable();
        showModal('invoice-modal');
    } catch (error) {
        showAlert('Error loading data: ' + error.message, 'error');
    }
}

function addInvoiceItem() {
    const productId = parseInt(document.getElementById('item-product').value);
    const quantity = parseInt(document.getElementById('item-quantity').value);

    if (!productId || !quantity) {
        showAlert('Please select a product and quantity', 'warning');
        return;
    }

    const product = allProducts.find(p => p.id === productId);
    if (!product) return;

    invoiceItems.push({
        product_id: product.id,
        description: product.name,
        quantity: quantity,
        unit_price: product.unit_price
    });

    document.getElementById('item-product').value = '';
    document.getElementById('item-quantity').value = '';
    updateInvoiceItemsTable();
}

function removeInvoiceItem(index) {
    invoiceItems.splice(index, 1);
    updateInvoiceItemsTable();
}

function updateInvoiceItemsTable() {
    const tbody = document.getElementById('invoice-items-tbody');
    if (invoiceItems.length === 0) {
        tbody.innerHTML = '<tr><td colspan="5" class="empty-state">No items added</td></tr>';
        document.getElementById('invoice-total').textContent = '$0.00';
        return;
    }

    tbody.innerHTML = invoiceItems.map((item, index) => `
        <tr>
            <td>${item.description}</td>
            <td>${item.quantity}</td>
            <td>${formatCurrency(item.unit_price)}</td>
            <td>${formatCurrency(item.quantity * item.unit_price)}</td>
            <td>
                <button type="button" class="btn btn-sm btn-danger" onclick="removeInvoiceItem(${index})">
                    <i class="fas fa-trash"></i>
                </button>
            </td>
        </tr>
    `).join('');

    const subtotal = invoiceItems.reduce((sum, item) => sum + (item.quantity * item.unit_price), 0);
    const tax = parseFloat(document.getElementById('invoice-tax').value) || 0;
    const discount = parseFloat(document.getElementById('invoice-discount').value) || 0;
    const total = subtotal + tax - discount;
    
    document.getElementById('invoice-total').textContent = formatCurrency(total);
}

document.addEventListener('submit', async function(e) {
    if (e.target.id === 'invoice-form') {
        e.preventDefault();

        if (invoiceItems.length === 0) {
            showAlert('Please add at least one item', 'warning');
            return;
        }

        const data = {
            customer_id: parseInt(document.getElementById('invoice-customer').value),
            invoice_date: document.getElementById('invoice-date').value,
            due_date: document.getElementById('invoice-due-date').value,
            tax: parseFloat(document.getElementById('invoice-tax').value) || 0,
            discount: parseFloat(document.getElementById('invoice-discount').value) || 0,
            notes: document.getElementById('invoice-notes').value,
            items: invoiceItems
        };

        try {
            await apiRequest('/invoices/', { method: 'POST', body: JSON.stringify(data) });
            showAlert('Invoice created successfully', 'success');
            closeModal('invoice-modal');
            loadInvoices();
        } catch (error) {
            showAlert('Error: ' + error.message, 'error');
        }
    }
});

async function deleteInvoice(id) {
    if (!confirm('Are you sure you want to delete this invoice?')) return;
    
    try {
        await apiRequest(`/invoices/${id}`, { method: 'DELETE' });
        showAlert('Invoice deleted successfully', 'success');
        loadInvoices();
    } catch (error) {
        showAlert('Error: ' + error.message, 'error');
    }
}

function getStatusClass(status) {
    const classes = {
        'DRAFT': 'info',
        'SENT': 'warning',
        'PAID': 'success',
        'CANCELLED': 'danger'
    };
    return classes[status] || 'info';
}

async function showAISummary(invoiceId) {
    try {
        showAlert('AI is generating invoice summary...', 'info');
        
        const result = await apiRequest(`/ai/invoice/${invoiceId}/summary`);
        
        const modal = document.createElement('div');
        modal.className = 'modal';
        modal.style.display = 'flex';
        modal.innerHTML = `
            <div class="modal-content">
                <div class="modal-header">
                    <h2><i class="fas fa-robot"></i> AI Invoice Summary</h2>
                    <button class="close-modal" onclick="this.closest('.modal').remove()">&times;</button>
                </div>
                <div class="modal-body">
                    <div class="ai-summary-content">
                        <p>${result.summary}</p>
                    </div>
                </div>
                <div class="action-buttons">
                    <button class="btn btn-primary" onclick="this.closest('.modal').remove()">Close</button>
                </div>
            </div>
        `;
        
        document.body.appendChild(modal);
        
    } catch (error) {
        showAlert('Failed to generate AI summary: ' + error.message, 'error');
    }
}
