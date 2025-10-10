async function loadPayments() {
    const page = document.getElementById('payments-page');
    page.innerHTML = `
        <div class="card">
            <div class="card-header">
                <h2><i class="fas fa-credit-card"></i> Payment Management</h2>
                <button class="btn btn-primary" onclick="showAddPaymentModal()">
                    <i class="fas fa-plus"></i> Add Payment
                </button>
            </div>
            <div class="table-container">
                <table>
                    <thead>
                        <tr>
                            <th>Date</th>
                            <th>Invoice</th>
                            <th>Amount</th>
                            <th>Method</th>
                            <th>Status</th>
                            <th>Reference</th>
                            <th>Actions</th>
                        </tr>
                    </thead>
                    <tbody id="payments-tbody">
                        <tr><td colspan="7" class="loading">Loading payments...</td></tr>
                    </tbody>
                </table>
            </div>
        </div>

        <div id="payment-modal" class="modal">
            <div class="modal-content">
                <div class="modal-header">
                    <h2>Add Payment</h2>
                    <button class="close-modal" onclick="closeModal('payment-modal')">&times;</button>
                </div>
                <form id="payment-form">
                    <div class="grid-2">
                        <div class="form-group">
                            <label>Invoice *</label>
                            <select id="payment-invoice" required></select>
                        </div>
                        <div class="form-group">
                            <label>Payment Date *</label>
                            <input type="date" id="payment-date" required>
                        </div>
                    </div>
                    <div class="grid-2">
                        <div class="form-group">
                            <label>Amount *</label>
                            <input type="number" id="payment-amount" required min="0" step="0.01">
                        </div>
                        <div class="form-group">
                            <label>Payment Method *</label>
                            <select id="payment-method" required>
                                <option value="CASH">Cash</option>
                                <option value="BANK_TRANSFER">Bank Transfer</option>
                                <option value="CREDIT_CARD">Credit Card</option>
                                <option value="CHECK">Check</option>
                                <option value="OTHER">Other</option>
                            </select>
                        </div>
                    </div>
                    <div class="form-group">
                        <label>Reference Number</label>
                        <input type="text" id="payment-reference">
                    </div>
                    <div class="action-buttons">
                        <button type="submit" class="btn btn-primary">Save Payment</button>
                        <button type="button" class="btn btn-secondary" onclick="closeModal('payment-modal')">Cancel</button>
                    </div>
                </form>
            </div>
        </div>
    `;

    try {
        const payments = await apiRequest('/payments/');
        const invoices = await apiRequest('/invoices/');
        displayPayments(payments, invoices);
    } catch (error) {
        showAlert('Error loading payments: ' + error.message, 'error');
    }
}

function displayPayments(payments, invoices) {
    const tbody = document.getElementById('payments-tbody');
    if (payments.length === 0) {
        tbody.innerHTML = '<tr><td colspan="7" class="empty-state">No payments found</td></tr>';
        return;
    }

    const invoiceMap = {};
    invoices.forEach(inv => invoiceMap[inv.id] = inv.invoice_number);

    tbody.innerHTML = payments.map(p => `
        <tr>
            <td>${formatDate(p.payment_date)}</td>
            <td>${invoiceMap[p.invoice_id] || '-'}</td>
            <td class="text-right">${formatCurrency(p.amount)}</td>
            <td>${p.payment_method}</td>
            <td><span class="badge badge-${getPaymentStatusClass(p.status)}">${p.status}</span></td>
            <td>${p.reference_number || '-'}</td>
            <td>
                <button class="btn btn-sm btn-danger" onclick="deletePayment(${p.id})">
                    <i class="fas fa-trash"></i>
                </button>
            </td>
        </tr>
    `).join('');
}

async function showAddPaymentModal() {
    document.getElementById('payment-form').reset();
    document.getElementById('payment-date').valueAsDate = new Date();

    try {
        const invoices = await apiRequest('/invoices/');
        const invoiceSelect = document.getElementById('payment-invoice');
        invoiceSelect.innerHTML = '<option value="">Select Invoice</option>' +
            invoices.map(inv => `<option value="${inv.id}">${inv.invoice_number} - ${formatCurrency(inv.total)}</option>`).join('');

        showModal('payment-modal');
    } catch (error) {
        showAlert('Error loading invoices: ' + error.message, 'error');
    }
}

document.addEventListener('submit', async function(e) {
    if (e.target.id === 'payment-form') {
        e.preventDefault();

        const data = {
            invoice_id: parseInt(document.getElementById('payment-invoice').value),
            payment_date: document.getElementById('payment-date').value,
            amount: parseFloat(document.getElementById('payment-amount').value),
            payment_method: document.getElementById('payment-method').value,
            reference_number: document.getElementById('payment-reference').value
        };

        try {
            await apiRequest('/payments/', { method: 'POST', body: JSON.stringify(data) });
            showAlert('Payment recorded successfully', 'success');
            closeModal('payment-modal');
            loadPayments();
        } catch (error) {
            showAlert('Error: ' + error.message, 'error');
        }
    }
});

async function deletePayment(id) {
    if (!confirm('Are you sure you want to delete this payment?')) return;
    
    try {
        await apiRequest(`/payments/${id}`, { method: 'DELETE' });
        showAlert('Payment deleted successfully', 'success');
        loadPayments();
    } catch (error) {
        showAlert('Error: ' + error.message, 'error');
    }
}

function getPaymentStatusClass(status) {
    const classes = {
        'PENDING': 'warning',
        'COMPLETED': 'success',
        'FAILED': 'danger'
    };
    return classes[status] || 'info';
}

async function loadRecurringInvoices() {
    const page = document.getElementById('recurring-invoices-page');
    page.innerHTML = `
        <div class="card">
            <div class="card-header">
                <h2><i class="fas fa-redo"></i> Recurring Invoices</h2>
            </div>
            <div class="table-container">
                <table>
                    <thead>
                        <tr>
                            <th>Customer</th>
                            <th>Frequency</th>
                            <th>Amount</th>
                            <th>Next Date</th>
                            <th>Active</th>
                        </tr>
                    </thead>
                    <tbody id="recurring-tbody">
                        <tr><td colspan="5" class="loading">Loading recurring invoices...</td></tr>
                    </tbody>
                </table>
            </div>
        </div>
    `;

    try {
        const recurring = await apiRequest('/recurring-invoices/');
        const tbody = document.getElementById('recurring-tbody');
        
        if (recurring.length === 0) {
            tbody.innerHTML = '<tr><td colspan="5" class="empty-state">No recurring invoices</td></tr>';
        } else {
            tbody.innerHTML = recurring.map(r => `
                <tr>
                    <td>${r.customer_id}</td>
                    <td>${r.frequency}</td>
                    <td>${formatCurrency(r.amount || 0)}</td>
                    <td>${formatDate(r.next_invoice_date)}</td>
                    <td><span class="badge ${r.is_active ? 'badge-success' : 'badge-danger'}">${r.is_active ? 'Active' : 'Inactive'}</span></td>
                </tr>
            `).join('');
        }
    } catch (error) {
        showAlert('Error loading recurring invoices: ' + error.message, 'error');
    }
}
