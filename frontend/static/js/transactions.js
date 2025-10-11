async function loadTransactions() {
    const page = document.getElementById('transactions-page');
    page.innerHTML = `
        <div class="card">
            <div class="card-header">
                <h2><i class="fas fa-exchange-alt"></i> Transaction Management</h2>
                <button class="btn btn-primary" onclick="showAddTransactionModal()">
                    <i class="fas fa-plus"></i> Add Transaction
                </button>
            </div>
            <div class="search-box">
                <select id="transaction-type-filter" onchange="loadTransactions()">
                    <option value="">All Types</option>
                    <option value="INCOME">Income</option>
                    <option value="EXPENSE">Expense</option>
                </select>
            </div>
            <div class="table-container">
                <table>
                    <thead>
                        <tr>
                            <th>Date</th>
                            <th>Type</th>
                            <th>Category</th>
                            <th>Description</th>
                            <th>Amount</th>
                            <th>Reference</th>
                            <th>Actions</th>
                        </tr>
                    </thead>
                    <tbody id="transactions-tbody">
                        <tr><td colspan="7" class="loading">Loading transactions...</td></tr>
                    </tbody>
                </table>
            </div>
        </div>

        <div id="transaction-modal" class="modal">
            <div class="modal-content">
                <div class="modal-header">
                    <h2 id="transaction-modal-title">Add Transaction</h2>
                    <button class="close-modal" onclick="closeModal('transaction-modal')">&times;</button>
                </div>
                <form id="transaction-form">
                    <input type="hidden" id="transaction-id">
                    <div class="grid-2">
                        <div class="form-group">
                            <label>Type *</label>
                            <select id="transaction-type" required>
                                <option value="INCOME">Income</option>
                                <option value="EXPENSE">Expense</option>
                            </select>
                        </div>
                        <div class="form-group">
                            <label>Date *</label>
                            <input type="date" id="transaction-date" required>
                        </div>
                    </div>
                    <div class="grid-2">
                        <div class="form-group">
                            <label>Category</label>
                            <div style="display: flex; gap: 8px;">
                                <input type="text" id="transaction-category" style="flex: 1;">
                                <button type="button" class="btn btn-secondary" onclick="suggestCategory()" title="AI Suggest Category">
                                    <i class="fas fa-magic"></i> AI
                                </button>
                            </div>
                            <small id="ai-category-suggestion" style="color: #666; display: none; margin-top: 4px;"></small>
                        </div>
                        <div class="form-group">
                            <label>Amount *</label>
                            <input type="number" id="transaction-amount" required min="0" step="0.01">
                        </div>
                    </div>
                    <div class="form-group">
                        <label>Description</label>
                        <textarea id="transaction-description" rows="2"></textarea>
                    </div>
                    <div class="form-group">
                        <label>Reference</label>
                        <input type="text" id="transaction-reference">
                    </div>
                    <div class="action-buttons">
                        <button type="submit" class="btn btn-primary">Save Transaction</button>
                        <button type="button" class="btn btn-secondary" onclick="closeModal('transaction-modal')">Cancel</button>
                    </div>
                </form>
            </div>
        </div>
    `;

    try {
        const type = document.getElementById('transaction-type-filter')?.value || '';
        const url = type ? `/transactions/?type=${type}` : '/transactions/';
        const transactions = await apiRequest(url);
        displayTransactions(transactions);
    } catch (error) {
        showAlert('Error loading transactions: ' + error.message, 'error');
    }
}

function displayTransactions(transactions) {
    const tbody = document.getElementById('transactions-tbody');
    if (transactions.length === 0) {
        tbody.innerHTML = '<tr><td colspan="7" class="empty-state">No transactions found</td></tr>';
        return;
    }

    tbody.innerHTML = transactions.map(t => `
        <tr>
            <td>${formatDate(t.transaction_date)}</td>
            <td><span class="badge ${t.type === 'INCOME' ? 'badge-success' : 'badge-danger'}">${t.type}</span></td>
            <td>${t.category || '-'}</td>
            <td>${t.description || '-'}</td>
            <td class="text-right">${formatCurrency(t.amount)}</td>
            <td>${t.reference || '-'}</td>
            <td>
                <button class="btn btn-sm btn-warning" onclick="checkFraud(${t.id})" title="AI Fraud Detection">
                    <i class="fas fa-shield-alt"></i>
                </button>
                <button class="btn btn-sm btn-danger" onclick="deleteTransaction(${t.id})">
                    <i class="fas fa-trash"></i>
                </button>
            </td>
        </tr>
    `).join('');
}

function showAddTransactionModal() {
    document.getElementById('transaction-modal-title').textContent = 'Add Transaction';
    document.getElementById('transaction-form').reset();
    document.getElementById('transaction-id').value = '';
    document.getElementById('transaction-date').valueAsDate = new Date();
    showModal('transaction-modal');
}

document.addEventListener('submit', async function(e) {
    if (e.target.id === 'transaction-form') {
        e.preventDefault();
        const data = {
            type: document.getElementById('transaction-type').value,
            transaction_date: document.getElementById('transaction-date').value,
            category: document.getElementById('transaction-category').value,
            amount: parseFloat(document.getElementById('transaction-amount').value),
            description: document.getElementById('transaction-description').value,
            reference: document.getElementById('transaction-reference').value
        };

        try {
            await apiRequest('/transactions/', { method: 'POST', body: JSON.stringify(data) });
            showAlert('Transaction created successfully', 'success');
            closeModal('transaction-modal');
            loadTransactions();
        } catch (error) {
            showAlert('Error: ' + error.message, 'error');
        }
    }
});

async function deleteTransaction(id) {
    if (!confirm('Are you sure you want to delete this transaction?')) return;
    
    try {
        await apiRequest(`/transactions/${id}`, { method: 'DELETE' });
        showAlert('Transaction deleted successfully', 'success');
        loadTransactions();
    } catch (error) {
        showAlert('Error: ' + error.message, 'error');
    }
}

async function suggestCategory() {
    const description = document.getElementById('transaction-description').value;
    const amount = parseFloat(document.getElementById('transaction-amount').value);
    const type = document.getElementById('transaction-type').value.toLowerCase();

    if (!description || !amount) {
        showAlert('Please enter description and amount first', 'warning');
        return;
    }

    const suggestionElement = document.getElementById('ai-category-suggestion');
    suggestionElement.style.display = 'block';
    suggestionElement.innerHTML = '<i class="fas fa-spinner fa-spin"></i> AI is analyzing...';

    try {
        const result = await apiRequest('/ai/categorize-transaction', {
            method: 'POST',
            body: JSON.stringify({
                description: description,
                amount: amount,
                transaction_type: type
            })
        });

        const categoryInput = document.getElementById('transaction-category');
        categoryInput.value = result.category;
        
        suggestionElement.innerHTML = `
            <i class="fas fa-robot"></i> AI suggested: <strong>${result.category}</strong> 
            (Confidence: ${(result.confidence * 100).toFixed(0)}%)
            <br><small>${result.reasoning}</small>
        `;
        suggestionElement.style.color = result.confidence > 0.7 ? '#27ae60' : '#f39c12';

    } catch (error) {
        suggestionElement.style.display = 'none';
        showAlert('AI categorization failed: ' + error.message, 'error');
    }
}

async function checkFraud(transactionId) {
    try {
        showAlert('AI is analyzing for fraud patterns...', 'info');
        
        const analysis = await apiRequest(`/ai/fraud-detection?transaction_id=${transactionId}`, {
            method: 'POST'
        });
        
        const modal = document.createElement('div');
        modal.className = 'modal';
        modal.style.display = 'flex';
        
        const getRiskLevel = (score) => {
            if (score >= 0.7) return { level: 'HIGH', color: '#e74c3c', icon: 'exclamation-triangle' };
            if (score >= 0.4) return { level: 'MEDIUM', color: '#f39c12', icon: 'exclamation-circle' };
            return { level: 'LOW', color: '#27ae60', icon: 'check-circle' };
        };
        
        const risk = getRiskLevel(analysis.risk_score);
        
        modal.innerHTML = `
            <div class="modal-content">
                <div class="modal-header">
                    <h2><i class="fas fa-shield-alt"></i> AI Fraud Detection Analysis</h2>
                    <button class="close-modal" onclick="this.closest('.modal').remove()">&times;</button>
                </div>
                <div class="modal-body">
                    <div class="fraud-analysis-content">
                        <div class="fraud-summary">
                            <div class="fraud-status ${analysis.is_suspicious ? 'suspicious' : 'normal'}">
                                <i class="fas fa-${risk.icon}" style="color: ${risk.color};"></i>
                                <h3>${analysis.is_suspicious ? 'SUSPICIOUS ACTIVITY DETECTED' : 'No Fraud Detected'}</h3>
                            </div>
                            <div class="risk-meter">
                                <h4>Risk Score</h4>
                                <div class="risk-bar">
                                    <div class="risk-fill" style="width: ${(analysis.risk_score * 100).toFixed(0)}%; background: ${risk.color};"></div>
                                </div>
                                <p style="color: ${risk.color}; font-weight: bold;">${risk.level} RISK (${(analysis.risk_score * 100).toFixed(0)}%)</p>
                            </div>
                        </div>
                        
                        ${analysis.reasons.length > 0 ? `
                        <div class="fraud-reasons">
                            <h4><i class="fas fa-list"></i> Analysis Findings</h4>
                            <ul>
                                ${analysis.reasons.map(reason => `<li>${reason}</li>`).join('')}
                            </ul>
                        </div>
                        ` : ''}
                        
                        ${analysis.recommendations.length > 0 ? `
                        <div class="fraud-recommendations">
                            <h4><i class="fas fa-lightbulb"></i> Recommendations</h4>
                            <ul>
                                ${analysis.recommendations.map(rec => `<li>${rec}</li>`).join('')}
                            </ul>
                        </div>
                        ` : ''}
                    </div>
                </div>
                <div class="action-buttons">
                    <button class="btn btn-primary" onclick="this.closest('.modal').remove()">Close</button>
                </div>
            </div>
        `;
        
        document.body.appendChild(modal);
        
    } catch (error) {
        showAlert('Fraud detection failed: ' + error.message, 'error');
    }
}
