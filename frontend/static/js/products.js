async function loadProducts() {
    const page = document.getElementById('products-page');
    page.innerHTML = `
        <div class="card">
            <div class="card-header">
                <h2><i class="fas fa-box"></i> Product & Inventory Management</h2>
                <button class="btn btn-primary" onclick="showAddProductModal()">
                    <i class="fas fa-plus"></i> Add Product
                </button>
            </div>
            <div class="search-box">
                <input type="text" id="product-search" placeholder="Search products..." onkeyup="filterProducts()">
                <button class="btn btn-warning" onclick="loadLowStockProducts()">
                    <i class="fas fa-exclamation-triangle"></i> Low Stock
                </button>
            </div>
            <div class="table-container">
                <table>
                    <thead>
                        <tr>
                            <th>SKU</th>
                            <th>Name</th>
                            <th>Category</th>
                            <th>Quantity</th>
                            <th>Cost Price</th>
                            <th>Unit Price</th>
                            <th>Reorder Level</th>
                            <th>Actions</th>
                        </tr>
                    </thead>
                    <tbody id="products-tbody">
                        <tr><td colspan="8" class="loading">Loading products...</td></tr>
                    </tbody>
                </table>
            </div>
        </div>

        <div id="product-modal" class="modal">
            <div class="modal-content">
                <div class="modal-header">
                    <h2 id="product-modal-title">Add Product</h2>
                    <button class="close-modal" onclick="closeModal('product-modal')">&times;</button>
                </div>
                <form id="product-form">
                    <input type="hidden" id="product-id">
                    <div class="grid-2">
                        <div class="form-group">
                            <label>SKU *</label>
                            <input type="text" id="product-sku" required>
                        </div>
                        <div class="form-group">
                            <label>Name *</label>
                            <input type="text" id="product-name" required>
                        </div>
                    </div>
                    <div class="form-group">
                        <label>Category</label>
                        <input type="text" id="product-category">
                    </div>
                    <div class="form-group">
                        <label>Description</label>
                        <div style="display: flex; flex-direction: column; gap: 8px;">
                            <textarea id="product-description" rows="3"></textarea>
                            <button type="button" class="btn btn-secondary" onclick="generateDescription()" style="align-self: flex-start;">
                                <i class="fas fa-magic"></i> Generate AI Description
                            </button>
                            <small id="ai-description-status" style="color: #666; display: none;"></small>
                        </div>
                    </div>
                    <div class="grid-2">
                        <div class="form-group">
                            <label>Quantity *</label>
                            <input type="number" id="product-quantity" required min="0">
                        </div>
                        <div class="form-group">
                            <label>Reorder Level *</label>
                            <input type="number" id="product-reorder" required min="0">
                        </div>
                    </div>
                    <div class="grid-2">
                        <div class="form-group">
                            <label>Cost Price *</label>
                            <input type="number" id="product-cost" required min="0" step="0.01">
                        </div>
                        <div class="form-group">
                            <label>Unit Price *</label>
                            <input type="number" id="product-price" required min="0" step="0.01">
                        </div>
                    </div>
                    <div class="action-buttons">
                        <button type="submit" class="btn btn-primary">Save Product</button>
                        <button type="button" class="btn btn-secondary" onclick="closeModal('product-modal')">Cancel</button>
                    </div>
                </form>
            </div>
        </div>
    `;

    try {
        const products = await apiRequest('/products/');
        displayProducts(products);
    } catch (error) {
        showAlert('Error loading products: ' + error.message, 'error');
    }
}

function displayProducts(products) {
    const tbody = document.getElementById('products-tbody');
    if (products.length === 0) {
        tbody.innerHTML = '<tr><td colspan="8" class="empty-state">No products found</td></tr>';
        return;
    }

    tbody.innerHTML = products.map(p => {
        const lowStock = p.quantity <= p.reorder_level;
        return `
        <tr ${lowStock ? 'style="background-color: #fee2e2;"' : ''}>
            <td>${p.sku}</td>
            <td>${p.name}</td>
            <td>${p.category || '-'}</td>
            <td>${p.quantity} ${lowStock ? '<i class="fas fa-exclamation-triangle" style="color: red;"></i>' : ''}</td>
            <td>${formatCurrency(p.cost_price)}</td>
            <td>${formatCurrency(p.unit_price)}</td>
            <td>${p.reorder_level}</td>
            <td>
                <button class="btn btn-sm btn-primary" onclick='editProduct(${JSON.stringify(p)})'>
                    <i class="fas fa-edit"></i>
                </button>
                <button class="btn btn-sm btn-danger" onclick="deleteProduct(${p.id})">
                    <i class="fas fa-trash"></i>
                </button>
                <button class="btn btn-sm btn-success" onclick="showDemandForecast(${p.id})" title="AI Demand Forecast">
                    <i class="fas fa-chart-line"></i>
                </button>
            </td>
        </tr>
    `}).join('');
}

async function loadLowStockProducts() {
    try {
        const products = await apiRequest('/products/low-stock');
        displayProducts(products);
        showAlert(`Found ${products.length} low stock products`, 'warning');
    } catch (error) {
        showAlert('Error loading low stock products: ' + error.message, 'error');
    }
}

function showAddProductModal() {
    document.getElementById('product-modal-title').textContent = 'Add Product';
    document.getElementById('product-form').reset();
    document.getElementById('product-id').value = '';
    showModal('product-modal');
}

function editProduct(product) {
    document.getElementById('product-modal-title').textContent = 'Edit Product';
    document.getElementById('product-id').value = product.id;
    document.getElementById('product-sku').value = product.sku;
    document.getElementById('product-name').value = product.name;
    document.getElementById('product-category').value = product.category || '';
    document.getElementById('product-description').value = product.description || '';
    document.getElementById('product-quantity').value = product.quantity;
    document.getElementById('product-reorder').value = product.reorder_level;
    document.getElementById('product-cost').value = product.cost_price;
    document.getElementById('product-price').value = product.unit_price;
    showModal('product-modal');
}

document.addEventListener('submit', async function(e) {
    if (e.target.id === 'product-form') {
        e.preventDefault();
        const id = document.getElementById('product-id').value;
        const data = {
            sku: document.getElementById('product-sku').value,
            name: document.getElementById('product-name').value,
            category: document.getElementById('product-category').value,
            description: document.getElementById('product-description').value,
            quantity: parseInt(document.getElementById('product-quantity').value),
            reorder_level: parseInt(document.getElementById('product-reorder').value),
            cost_price: parseFloat(document.getElementById('product-cost').value),
            unit_price: parseFloat(document.getElementById('product-price').value)
        };

        try {
            if (id) {
                await apiRequest(`/products/${id}`, { method: 'PUT', body: JSON.stringify(data) });
                showAlert('Product updated successfully', 'success');
            } else {
                await apiRequest('/products/', { method: 'POST', body: JSON.stringify(data) });
                showAlert('Product created successfully', 'success');
            }
            closeModal('product-modal');
            loadProducts();
        } catch (error) {
            showAlert('Error: ' + error.message, 'error');
        }
    }
});

async function deleteProduct(id) {
    if (!confirm('Are you sure you want to delete this product?')) return;
    
    try {
        await apiRequest(`/products/${id}`, { method: 'DELETE' });
        showAlert('Product deleted successfully', 'success');
        loadProducts();
    } catch (error) {
        showAlert('Error: ' + error.message, 'error');
    }
}

function filterProducts() {
    const search = document.getElementById('product-search').value.toLowerCase();
    const rows = document.querySelectorAll('#products-tbody tr');
    
    rows.forEach(row => {
        const text = row.textContent.toLowerCase();
        row.style.display = text.includes(search) ? '' : 'none';
    });
}

async function generateDescription() {
    const name = document.getElementById('product-name').value;
    const category = document.getElementById('product-category').value;
    const price = parseFloat(document.getElementById('product-price').value);
    const existingDesc = document.getElementById('product-description').value;

    if (!name || !price) {
        showAlert('Please enter product name and price first', 'warning');
        return;
    }

    const statusElement = document.getElementById('ai-description-status');
    statusElement.style.display = 'block';
    statusElement.innerHTML = '<i class="fas fa-spinner fa-spin"></i> AI is generating description...';

    try {
        const result = await apiRequest('/ai/generate-product-description', {
            method: 'POST',
            body: JSON.stringify({
                product_name: name,
                category: category || 'General',
                price: price,
                existing_description: existingDesc || null
            })
        });

        const descriptionField = document.getElementById('product-description');
        descriptionField.value = result.description;
        
        statusElement.innerHTML = `
            <i class="fas fa-check-circle" style="color: #27ae60;"></i> AI generated description successfully!
            <br><small><strong>Key Features:</strong> ${result.features.join(', ')}</small>
            <br><small><strong>Selling Points:</strong> ${result.selling_points.join(', ')}</small>
        `;
        statusElement.style.color = '#27ae60';

        setTimeout(() => {
            statusElement.style.display = 'none';
        }, 10000);

    } catch (error) {
        statusElement.style.display = 'none';
        showAlert('AI description generation failed: ' + error.message, 'error');
    }
}

async function showDemandForecast(productId) {
    try {
        showAlert('AI is analyzing demand patterns...', 'info');
        
        const forecast = await apiRequest(`/ai/demand-forecast/${productId}`);
        
        const modal = document.createElement('div');
        modal.className = 'modal';
        modal.style.display = 'flex';
        
        const getTrendIcon = (trend) => {
            if (trend === 'growing' || trend === 'increasing') return '<i class="fas fa-arrow-up" style="color: #27ae60;"></i>';
            if (trend === 'declining' || trend === 'decreasing') return '<i class="fas fa-arrow-down" style="color: #e74c3c;"></i>';
            return '<i class="fas fa-minus" style="color: #f39c12;"></i>';
        };
        
        modal.innerHTML = `
            <div class="modal-content">
                <div class="modal-header">
                    <h2><i class="fas fa-chart-line"></i> AI Demand Forecast: ${forecast.product_name}</h2>
                    <button class="close-modal" onclick="this.closest('.modal').remove()">&times;</button>
                </div>
                <div class="modal-body">
                    <div class="ai-forecast-content">
                        <div class="forecast-summary">
                            <div class="forecast-metric">
                                <h3>Predicted Demand (30 days)</h3>
                                <div class="metric-value">${forecast.predicted_demand} units</div>
                                <small>Confidence: ${(forecast.confidence * 100).toFixed(0)}%</small>
                            </div>
                            <div class="forecast-metric">
                                <h3>Trend</h3>
                                <div class="metric-value">${getTrendIcon(forecast.trend)} ${forecast.trend}</div>
                            </div>
                            <div class="forecast-metric">
                                <h3>Recommended Reorder</h3>
                                <div class="metric-value">${forecast.recommended_reorder_quantity} units</div>
                            </div>
                        </div>
                        <div class="forecast-reasoning">
                            <h3><i class="fas fa-brain"></i> AI Analysis</h3>
                            <p>${forecast.reasoning}</p>
                        </div>
                    </div>
                </div>
                <div class="action-buttons">
                    <button class="btn btn-primary" onclick="this.closest('.modal').remove()">Close</button>
                </div>
            </div>
        `;
        
        document.body.appendChild(modal);
        
    } catch (error) {
        showAlert('Demand forecast failed: ' + error.message, 'error');
    }
}
