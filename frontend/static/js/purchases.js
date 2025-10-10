let purchaseItems = [];

async function loadPurchases() {
    const page = document.getElementById('purchases-page');
    page.innerHTML = `
        <div class="card">
            <div class="card-header">
                <h2><i class="fas fa-shopping-cart"></i> Purchase Orders</h2>
                <button class="btn btn-primary" onclick="showAddPurchaseModal()">
                    <i class="fas fa-plus"></i> Create Purchase Order
                </button>
            </div>
            <div class="table-container">
                <table>
                    <thead>
                        <tr>
                            <th>Purchase #</th>
                            <th>Supplier</th>
                            <th>Date</th>
                            <th>Total</th>
                            <th>Status</th>
                            <th>Actions</th>
                        </tr>
                    </thead>
                    <tbody id="purchases-tbody">
                        <tr><td colspan="6" class="loading">Loading purchases...</td></tr>
                    </tbody>
                </table>
            </div>
        </div>

        <div id="purchase-modal" class="modal">
            <div class="modal-content">
                <div class="modal-header">
                    <h2>Create Purchase Order</h2>
                    <button class="close-modal" onclick="closeModal('purchase-modal')">&times;</button>
                </div>
                <form id="purchase-form">
                    <div class="grid-2">
                        <div class="form-group">
                            <label>Supplier *</label>
                            <select id="purchase-supplier" required></select>
                        </div>
                        <div class="form-group">
                            <label>Purchase Date *</label>
                            <input type="date" id="purchase-date" required>
                        </div>
                    </div>
                    <div class="form-group">
                        <label>Tax</label>
                        <input type="number" id="purchase-tax" min="0" step="0.01" value="0">
                    </div>
                    
                    <h3>Purchase Items</h3>
                    <div class="flex-between mb-20">
                        <select id="purchase-item-product"></select>
                        <input type="number" id="purchase-item-quantity" placeholder="Quantity" min="1" style="width: 120px;">
                        <button type="button" class="btn btn-secondary" onclick="addPurchaseItem()">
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
                            <tbody id="purchase-items-tbody"></tbody>
                        </table>
                    </div>
                    <div class="text-right">
                        <h3>Total: <span id="purchase-total">$0.00</span></h3>
                    </div>
                    <div class="form-group">
                        <label>Notes</label>
                        <textarea id="purchase-notes" rows="2"></textarea>
                    </div>
                    <div class="action-buttons">
                        <button type="submit" class="btn btn-primary">Create Purchase Order</button>
                        <button type="button" class="btn btn-secondary" onclick="closeModal('purchase-modal')">Cancel</button>
                    </div>
                </form>
            </div>
        </div>
    `;

    try {
        const purchases = await apiRequest('/purchases/');
        const suppliers = await apiRequest('/suppliers/');
        displayPurchases(purchases, suppliers);
    } catch (error) {
        showAlert('Error loading purchases: ' + error.message, 'error');
    }
}

function displayPurchases(purchases, suppliers) {
    const tbody = document.getElementById('purchases-tbody');
    if (purchases.length === 0) {
        tbody.innerHTML = '<tr><td colspan="6" class="empty-state">No purchases found</td></tr>';
        return;
    }

    const supplierMap = {};
    suppliers.forEach(s => supplierMap[s.id] = s.name);

    tbody.innerHTML = purchases.map(p => `
        <tr>
            <td>${p.purchase_number}</td>
            <td>${supplierMap[p.supplier_id] || '-'}</td>
            <td>${formatDate(p.purchase_date)}</td>
            <td class="text-right">${formatCurrency(p.total)}</td>
            <td><span class="badge badge-${getPurchaseStatusClass(p.status)}">${p.status}</span></td>
            <td>
                <button class="btn btn-sm btn-danger" onclick="deletePurchase(${p.id})">
                    <i class="fas fa-trash"></i>
                </button>
            </td>
        </tr>
    `).join('');
}

async function showAddPurchaseModal() {
    purchaseItems = [];
    document.getElementById('purchase-form').reset();
    document.getElementById('purchase-date').valueAsDate = new Date();

    try {
        const suppliers = await apiRequest('/suppliers/');
        allProducts = await apiRequest('/products/');

        const supplierSelect = document.getElementById('purchase-supplier');
        supplierSelect.innerHTML = '<option value="">Select Supplier</option>' +
            suppliers.map(s => `<option value="${s.id}">${s.name}</option>`).join('');

        const productSelect = document.getElementById('purchase-item-product');
        productSelect.innerHTML = '<option value="">Select Product</option>' +
            allProducts.map(p => `<option value="${p.id}">${p.name} - ${formatCurrency(p.cost_price)}</option>`).join('');

        updatePurchaseItemsTable();
        showModal('purchase-modal');
    } catch (error) {
        showAlert('Error loading data: ' + error.message, 'error');
    }
}

function addPurchaseItem() {
    const productId = parseInt(document.getElementById('purchase-item-product').value);
    const quantity = parseInt(document.getElementById('purchase-item-quantity').value);

    if (!productId || !quantity) {
        showAlert('Please select a product and quantity', 'warning');
        return;
    }

    const product = allProducts.find(p => p.id === productId);
    if (!product) return;

    purchaseItems.push({
        product_id: product.id,
        description: product.name,
        quantity: quantity,
        unit_price: product.cost_price
    });

    document.getElementById('purchase-item-product').value = '';
    document.getElementById('purchase-item-quantity').value = '';
    updatePurchaseItemsTable();
}

function removePurchaseItem(index) {
    purchaseItems.splice(index, 1);
    updatePurchaseItemsTable();
}

function updatePurchaseItemsTable() {
    const tbody = document.getElementById('purchase-items-tbody');
    if (purchaseItems.length === 0) {
        tbody.innerHTML = '<tr><td colspan="5" class="empty-state">No items added</td></tr>';
        document.getElementById('purchase-total').textContent = '$0.00';
        return;
    }

    tbody.innerHTML = purchaseItems.map((item, index) => `
        <tr>
            <td>${item.description}</td>
            <td>${item.quantity}</td>
            <td>${formatCurrency(item.unit_price)}</td>
            <td>${formatCurrency(item.quantity * item.unit_price)}</td>
            <td>
                <button type="button" class="btn btn-sm btn-danger" onclick="removePurchaseItem(${index})">
                    <i class="fas fa-trash"></i>
                </button>
            </td>
        </tr>
    `).join('');

    const subtotal = purchaseItems.reduce((sum, item) => sum + (item.quantity * item.unit_price), 0);
    const tax = parseFloat(document.getElementById('purchase-tax').value) || 0;
    const total = subtotal + tax;
    
    document.getElementById('purchase-total').textContent = formatCurrency(total);
}

document.addEventListener('submit', async function(e) {
    if (e.target.id === 'purchase-form') {
        e.preventDefault();

        if (purchaseItems.length === 0) {
            showAlert('Please add at least one item', 'warning');
            return;
        }

        const data = {
            supplier_id: parseInt(document.getElementById('purchase-supplier').value),
            purchase_date: document.getElementById('purchase-date').value,
            tax: parseFloat(document.getElementById('purchase-tax').value) || 0,
            notes: document.getElementById('purchase-notes').value,
            items: purchaseItems
        };

        try {
            await apiRequest('/purchases/', { method: 'POST', body: JSON.stringify(data) });
            showAlert('Purchase order created successfully', 'success');
            closeModal('purchase-modal');
            loadPurchases();
        } catch (error) {
            showAlert('Error: ' + error.message, 'error');
        }
    }
});

async function deletePurchase(id) {
    if (!confirm('Are you sure you want to delete this purchase order?')) return;
    
    try {
        await apiRequest(`/purchases/${id}`, { method: 'DELETE' });
        showAlert('Purchase order deleted successfully', 'success');
        loadPurchases();
    } catch (error) {
        showAlert('Error: ' + error.message, 'error');
    }
}

function getPurchaseStatusClass(status) {
    const classes = {
        'PENDING': 'warning',
        'ORDERED': 'info',
        'RECEIVED': 'success',
        'CANCELLED': 'danger'
    };
    return classes[status] || 'info';
}
