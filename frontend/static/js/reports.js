async function loadReports() {
    const page = document.getElementById('reports-page');
    page.innerHTML = `
        <div class="card">
            <div class="card-header">
                <h2><i class="fas fa-file-alt"></i> Reports & Export</h2>
            </div>

            <div class="grid-2">
                <div class="stat-card">
                    <h3><i class="fas fa-chart-line"></i> Sales Report</h3>
                    <p>Export sales transactions with date filtering</p>
                    <div class="form-group">
                        <label>Start Date</label>
                        <input type="date" id="sales-start-date">
                    </div>
                    <div class="form-group">
                        <label>End Date</label>
                        <input type="date" id="sales-end-date">
                    </div>
                    <button class="btn btn-primary btn-full" onclick="exportSalesReport()">
                        <i class="fas fa-download"></i> Export Sales CSV
                    </button>
                </div>

                <div class="stat-card">
                    <h3><i class="fas fa-receipt"></i> Expense Report</h3>
                    <p>Export expense transactions with date filtering</p>
                    <div class="form-group">
                        <label>Start Date</label>
                        <input type="date" id="expense-start-date">
                    </div>
                    <div class="form-group">
                        <label>End Date</label>
                        <input type="date" id="expense-end-date">
                    </div>
                    <button class="btn btn-primary btn-full" onclick="exportExpenseReport()">
                        <i class="fas fa-download"></i> Export Expenses CSV
                    </button>
                </div>

                <div class="stat-card">
                    <h3><i class="fas fa-boxes"></i> Inventory Report</h3>
                    <p>Current inventory status and stock levels</p>
                    <br><br>
                    <button class="btn btn-primary btn-full" onclick="exportInventoryReport()">
                        <i class="fas fa-download"></i> Export Inventory CSV
                    </button>
                </div>

                <div class="stat-card">
                    <h3><i class="fas fa-file-pdf"></i> Profit & Loss Report</h3>
                    <p>Comprehensive financial report in PDF format</p>
                    <div class="form-group">
                        <label>Start Date</label>
                        <input type="date" id="pl-start-date">
                    </div>
                    <div class="form-group">
                        <label>End Date</label>
                        <input type="date" id="pl-end-date">
                    </div>
                    <button class="btn btn-danger btn-full" onclick="exportProfitLossReport()">
                        <i class="fas fa-file-pdf"></i> Generate PDF Report
                    </button>
                </div>
            </div>

            <div class="card mt-20">
                <h3>Batch Operations</h3>
                <div class="grid-2">
                    <div>
                        <h4>Import Products</h4>
                        <p>Upload CSV file to bulk import products</p>
                        <input type="file" id="import-products-file" accept=".csv">
                        <button class="btn btn-secondary mt-20" onclick="importProducts()">
                            <i class="fas fa-upload"></i> Import Products
                        </button>
                    </div>
                    <div>
                        <h4>Import Customers</h4>
                        <p>Upload CSV file to bulk import customers</p>
                        <input type="file" id="import-customers-file" accept=".csv">
                        <button class="btn btn-secondary mt-20" onclick="importCustomers()">
                            <i class="fas fa-upload"></i> Import Customers
                        </button>
                    </div>
                </div>
            </div>
        </div>
    `;

    const today = new Date();
    const firstDay = new Date(today.getFullYear(), today.getMonth(), 1);
    
    document.getElementById('sales-start-date').valueAsDate = firstDay;
    document.getElementById('sales-end-date').valueAsDate = today;
    document.getElementById('expense-start-date').valueAsDate = firstDay;
    document.getElementById('expense-end-date').valueAsDate = today;
    document.getElementById('pl-start-date').valueAsDate = firstDay;
    document.getElementById('pl-end-date').valueAsDate = today;
}

async function exportSalesReport() {
    const startDate = document.getElementById('sales-start-date').value;
    const endDate = document.getElementById('sales-end-date').value;
    
    const url = `/api/reports/sales/csv?start_date=${startDate}&end_date=${endDate}`;
    window.open(url, '_blank');
    showAlert('Sales report export started', 'success');
}

async function exportExpenseReport() {
    const startDate = document.getElementById('expense-start-date').value;
    const endDate = document.getElementById('expense-end-date').value;
    
    const url = `/api/reports/expenses/csv?start_date=${startDate}&end_date=${endDate}`;
    window.open(url, '_blank');
    showAlert('Expense report export started', 'success');
}

async function exportInventoryReport() {
    const url = '/api/reports/inventory/csv';
    window.open(url, '_blank');
    showAlert('Inventory report export started', 'success');
}

async function exportProfitLossReport() {
    const startDate = document.getElementById('pl-start-date').value;
    const endDate = document.getElementById('pl-end-date').value;
    
    const url = `/api/reports/profit-loss/pdf?start_date=${startDate}&end_date=${endDate}`;
    window.open(url, '_blank');
    showAlert('P&L report generation started', 'success');
}

async function importProducts() {
    const fileInput = document.getElementById('import-products-file');
    if (!fileInput.files[0]) {
        showAlert('Please select a file', 'warning');
        return;
    }

    const formData = new FormData();
    formData.append('file', fileInput.files[0]);

    try {
        const response = await fetch('/api/batch/products/import', {
            method: 'POST',
            headers: {
                'Authorization': `Bearer ${getToken()}`
            },
            body: formData
        });

        const data = await response.json();
        if (response.ok) {
            showAlert(`Successfully imported ${data.imported} products`, 'success');
            fileInput.value = '';
        } else {
            throw new Error(data.detail || 'Import failed');
        }
    } catch (error) {
        showAlert('Error: ' + error.message, 'error');
    }
}

async function importCustomers() {
    const fileInput = document.getElementById('import-customers-file');
    if (!fileInput.files[0]) {
        showAlert('Please select a file', 'warning');
        return;
    }

    const formData = new FormData();
    formData.append('file', fileInput.files[0]);

    try {
        const response = await fetch('/api/batch/customers/import', {
            method: 'POST',
            headers: {
                'Authorization': `Bearer ${getToken()}`
            },
            body: formData
        });

        const data = await response.json();
        if (response.ok) {
            showAlert(`Successfully imported ${data.imported} customers`, 'success');
            fileInput.value = '';
        } else {
            throw new Error(data.detail || 'Import failed');
        }
    } catch (error) {
        showAlert('Error: ' + error.message, 'error');
    }
}
