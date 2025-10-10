async function loadCustomers() {
    const page = document.getElementById('customers-page');
    page.innerHTML = `
        <div class="card">
            <div class="card-header">
                <h2><i class="fas fa-users"></i> Customer Management</h2>
                <button class="btn btn-primary" onclick="showAddCustomerModal()">
                    <i class="fas fa-plus"></i> Add Customer
                </button>
            </div>
            <div class="search-box">
                <input type="text" id="customer-search" placeholder="Search customers..." onkeyup="filterCustomers()">
            </div>
            <div class="table-container">
                <table>
                    <thead>
                        <tr>
                            <th>Name</th>
                            <th>Email</th>
                            <th>Phone</th>
                            <th>Company</th>
                            <th>Actions</th>
                        </tr>
                    </thead>
                    <tbody id="customers-tbody">
                        <tr><td colspan="5" class="loading">Loading customers...</td></tr>
                    </tbody>
                </table>
            </div>
        </div>

        <div id="customer-modal" class="modal">
            <div class="modal-content">
                <div class="modal-header">
                    <h2 id="customer-modal-title">Add Customer</h2>
                    <button class="close-modal" onclick="closeModal('customer-modal')">&times;</button>
                </div>
                <form id="customer-form">
                    <input type="hidden" id="customer-id">
                    <div class="form-group">
                        <label>Name *</label>
                        <input type="text" id="customer-name" required>
                    </div>
                    <div class="form-group">
                        <label>Email *</label>
                        <input type="email" id="customer-email" required>
                    </div>
                    <div class="grid-2">
                        <div class="form-group">
                            <label>Phone</label>
                            <input type="text" id="customer-phone">
                        </div>
                        <div class="form-group">
                            <label>Company</label>
                            <input type="text" id="customer-company">
                        </div>
                    </div>
                    <div class="form-group">
                        <label>Address</label>
                        <textarea id="customer-address" rows="3"></textarea>
                    </div>
                    <div class="action-buttons">
                        <button type="submit" class="btn btn-primary">Save Customer</button>
                        <button type="button" class="btn btn-secondary" onclick="closeModal('customer-modal')">Cancel</button>
                    </div>
                </form>
            </div>
        </div>
    `;

    try {
        const customers = await apiRequest('/customers/');
        displayCustomers(customers);
    } catch (error) {
        showAlert('Error loading customers: ' + error.message, 'error');
    }
}

function displayCustomers(customers) {
    const tbody = document.getElementById('customers-tbody');
    if (customers.length === 0) {
        tbody.innerHTML = '<tr><td colspan="5" class="empty-state">No customers found</td></tr>';
        return;
    }

    tbody.innerHTML = customers.map(c => `
        <tr>
            <td>${c.name}</td>
            <td>${c.email}</td>
            <td>${c.phone || '-'}</td>
            <td>${c.company || '-'}</td>
            <td>
                <button class="btn btn-sm btn-primary" onclick='editCustomer(${JSON.stringify(c)})'>
                    <i class="fas fa-edit"></i>
                </button>
                <button class="btn btn-sm btn-danger" onclick="deleteCustomer(${c.id})">
                    <i class="fas fa-trash"></i>
                </button>
            </td>
        </tr>
    `).join('');
}

function showAddCustomerModal() {
    document.getElementById('customer-modal-title').textContent = 'Add Customer';
    document.getElementById('customer-form').reset();
    document.getElementById('customer-id').value = '';
    showModal('customer-modal');
}

function editCustomer(customer) {
    document.getElementById('customer-modal-title').textContent = 'Edit Customer';
    document.getElementById('customer-id').value = customer.id;
    document.getElementById('customer-name').value = customer.name;
    document.getElementById('customer-email').value = customer.email;
    document.getElementById('customer-phone').value = customer.phone || '';
    document.getElementById('customer-company').value = customer.company || '';
    document.getElementById('customer-address').value = customer.address || '';
    showModal('customer-modal');
}

document.addEventListener('submit', async function(e) {
    if (e.target.id === 'customer-form') {
        e.preventDefault();
        const id = document.getElementById('customer-id').value;
        const data = {
            name: document.getElementById('customer-name').value,
            email: document.getElementById('customer-email').value,
            phone: document.getElementById('customer-phone').value,
            company: document.getElementById('customer-company').value,
            address: document.getElementById('customer-address').value
        };

        try {
            if (id) {
                await apiRequest(`/customers/${id}`, { method: 'PUT', body: JSON.stringify(data) });
                showAlert('Customer updated successfully', 'success');
            } else {
                await apiRequest('/customers/', { method: 'POST', body: JSON.stringify(data) });
                showAlert('Customer created successfully', 'success');
            }
            closeModal('customer-modal');
            loadCustomers();
        } catch (error) {
            showAlert('Error: ' + error.message, 'error');
        }
    }
});

async function deleteCustomer(id) {
    if (!confirm('Are you sure you want to delete this customer?')) return;
    
    try {
        await apiRequest(`/customers/${id}`, { method: 'DELETE' });
        showAlert('Customer deleted successfully', 'success');
        loadCustomers();
    } catch (error) {
        showAlert('Error: ' + error.message, 'error');
    }
}

function filterCustomers() {
    const search = document.getElementById('customer-search').value.toLowerCase();
    const rows = document.querySelectorAll('#customers-tbody tr');
    
    rows.forEach(row => {
        const text = row.textContent.toLowerCase();
        row.style.display = text.includes(search) ? '' : 'none';
    });
}
