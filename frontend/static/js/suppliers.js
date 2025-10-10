async function loadSuppliers() {
    const page = document.getElementById('suppliers-page');
    page.innerHTML = `
        <div class="card">
            <div class="card-header">
                <h2><i class="fas fa-truck"></i> Supplier Management</h2>
                <button class="btn btn-primary" onclick="showAddSupplierModal()">
                    <i class="fas fa-plus"></i> Add Supplier
                </button>
            </div>
            <div class="search-box">
                <input type="text" id="supplier-search" placeholder="Search suppliers..." onkeyup="filterSuppliers()">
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
                    <tbody id="suppliers-tbody">
                        <tr><td colspan="5" class="loading">Loading suppliers...</td></tr>
                    </tbody>
                </table>
            </div>
        </div>

        <div id="supplier-modal" class="modal">
            <div class="modal-content">
                <div class="modal-header">
                    <h2 id="supplier-modal-title">Add Supplier</h2>
                    <button class="close-modal" onclick="closeModal('supplier-modal')">&times;</button>
                </div>
                <form id="supplier-form">
                    <input type="hidden" id="supplier-id">
                    <div class="form-group">
                        <label>Name *</label>
                        <input type="text" id="supplier-name" required>
                    </div>
                    <div class="form-group">
                        <label>Email *</label>
                        <input type="email" id="supplier-email" required>
                    </div>
                    <div class="grid-2">
                        <div class="form-group">
                            <label>Phone</label>
                            <input type="text" id="supplier-phone">
                        </div>
                        <div class="form-group">
                            <label>Company</label>
                            <input type="text" id="supplier-company">
                        </div>
                    </div>
                    <div class="form-group">
                        <label>Address</label>
                        <textarea id="supplier-address" rows="3"></textarea>
                    </div>
                    <div class="action-buttons">
                        <button type="submit" class="btn btn-primary">Save Supplier</button>
                        <button type="button" class="btn btn-secondary" onclick="closeModal('supplier-modal')">Cancel</button>
                    </div>
                </form>
            </div>
        </div>
    `;

    try {
        const suppliers = await apiRequest('/suppliers/');
        displaySuppliers(suppliers);
    } catch (error) {
        showAlert('Error loading suppliers: ' + error.message, 'error');
    }
}

function displaySuppliers(suppliers) {
    const tbody = document.getElementById('suppliers-tbody');
    if (suppliers.length === 0) {
        tbody.innerHTML = '<tr><td colspan="5" class="empty-state">No suppliers found</td></tr>';
        return;
    }

    tbody.innerHTML = suppliers.map(s => `
        <tr>
            <td>${s.name}</td>
            <td>${s.email}</td>
            <td>${s.phone || '-'}</td>
            <td>${s.company || '-'}</td>
            <td>
                <button class="btn btn-sm btn-primary" onclick='editSupplier(${JSON.stringify(s)})'>
                    <i class="fas fa-edit"></i>
                </button>
                <button class="btn btn-sm btn-danger" onclick="deleteSupplier(${s.id})">
                    <i class="fas fa-trash"></i>
                </button>
            </td>
        </tr>
    `).join('');
}

function showAddSupplierModal() {
    document.getElementById('supplier-modal-title').textContent = 'Add Supplier';
    document.getElementById('supplier-form').reset();
    document.getElementById('supplier-id').value = '';
    showModal('supplier-modal');
}

function editSupplier(supplier) {
    document.getElementById('supplier-modal-title').textContent = 'Edit Supplier';
    document.getElementById('supplier-id').value = supplier.id;
    document.getElementById('supplier-name').value = supplier.name;
    document.getElementById('supplier-email').value = supplier.email;
    document.getElementById('supplier-phone').value = supplier.phone || '';
    document.getElementById('supplier-company').value = supplier.company || '';
    document.getElementById('supplier-address').value = supplier.address || '';
    showModal('supplier-modal');
}

document.addEventListener('submit', async function(e) {
    if (e.target.id === 'supplier-form') {
        e.preventDefault();
        const id = document.getElementById('supplier-id').value;
        const data = {
            name: document.getElementById('supplier-name').value,
            email: document.getElementById('supplier-email').value,
            phone: document.getElementById('supplier-phone').value,
            company: document.getElementById('supplier-company').value,
            address: document.getElementById('supplier-address').value
        };

        try {
            if (id) {
                await apiRequest(`/suppliers/${id}`, { method: 'PUT', body: JSON.stringify(data) });
                showAlert('Supplier updated successfully', 'success');
            } else {
                await apiRequest('/suppliers/', { method: 'POST', body: JSON.stringify(data) });
                showAlert('Supplier created successfully', 'success');
            }
            closeModal('supplier-modal');
            loadSuppliers();
        } catch (error) {
            showAlert('Error: ' + error.message, 'error');
        }
    }
});

async function deleteSupplier(id) {
    if (!confirm('Are you sure you want to delete this supplier?')) return;
    
    try {
        await apiRequest(`/suppliers/${id}`, { method: 'DELETE' });
        showAlert('Supplier deleted successfully', 'success');
        loadSuppliers();
    } catch (error) {
        showAlert('Error: ' + error.message, 'error');
    }
}

function filterSuppliers() {
    const search = document.getElementById('supplier-search').value.toLowerCase();
    const rows = document.querySelectorAll('#suppliers-tbody tr');
    
    rows.forEach(row => {
        const text = row.textContent.toLowerCase();
        row.style.display = text.includes(search) ? '' : 'none';
    });
}
