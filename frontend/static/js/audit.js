async function loadAuditLogs() {
    const page = document.getElementById('audit-logs-page');
    page.innerHTML = `
        <div class="card">
            <div class="card-header">
                <h2><i class="fas fa-history"></i> Audit Logs & Activity</h2>
            </div>
            
            <div class="search-box">
                <select id="audit-action-filter" onchange="loadAuditLogs()">
                    <option value="">All Actions</option>
                    <option value="CREATE">Create</option>
                    <option value="UPDATE">Update</option>
                    <option value="DELETE">Delete</option>
                    <option value="LOGIN">Login</option>
                </select>
                <select id="audit-entity-filter" onchange="loadAuditLogs()">
                    <option value="">All Entities</option>
                    <option value="PRODUCT">Product</option>
                    <option value="CUSTOMER">Customer</option>
                    <option value="INVOICE">Invoice</option>
                    <option value="TRANSACTION">Transaction</option>
                    <option value="USER">User</option>
                </select>
            </div>

            <div class="table-container">
                <table>
                    <thead>
                        <tr>
                            <th>Timestamp</th>
                            <th>User</th>
                            <th>Action</th>
                            <th>Entity Type</th>
                            <th>Entity ID</th>
                            <th>Details</th>
                        </tr>
                    </thead>
                    <tbody id="audit-logs-tbody">
                        <tr><td colspan="6" class="loading">Loading audit logs...</td></tr>
                    </tbody>
                </table>
            </div>

            <div class="stats-grid mt-20">
                <div class="stat-card">
                    <h3>Activity Summary</h3>
                    <div id="activity-summary" class="loading">Loading...</div>
                </div>
            </div>
        </div>
    `;

    try {
        const action = document.getElementById('audit-action-filter')?.value || '';
        const entityType = document.getElementById('audit-entity-filter')?.value || '';
        
        let url = '/audit-logs/';
        const params = [];
        if (action) params.push(`action=${action}`);
        if (entityType) params.push(`entity_type=${entityType}`);
        if (params.length > 0) url += '?' + params.join('&');

        const logs = await apiRequest(url);
        const summary = await apiRequest('/audit-logs/activity-summary');
        
        displayAuditLogs(logs);
        displayActivitySummary(summary);
    } catch (error) {
        showAlert('Error loading audit logs: ' + error.message, 'error');
    }
}

function displayAuditLogs(logs) {
    const tbody = document.getElementById('audit-logs-tbody');
    if (logs.length === 0) {
        tbody.innerHTML = '<tr><td colspan="6" class="empty-state">No audit logs found</td></tr>';
        return;
    }

    tbody.innerHTML = logs.map(log => `
        <tr>
            <td>${formatDate(log.timestamp)}</td>
            <td>${log.user_id}</td>
            <td><span class="badge ${getActionClass(log.action)}">${log.action}</span></td>
            <td>${log.entity_type || '-'}</td>
            <td>${log.entity_id || '-'}</td>
            <td>${log.details || '-'}</td>
        </tr>
    `).join('');
}

function displayActivitySummary(summary) {
    const summaryDiv = document.getElementById('activity-summary');
    summaryDiv.innerHTML = `
        <div><strong>Total Actions:</strong> ${summary.total || 0}</div>
        <div><strong>Creates:</strong> ${summary.creates || 0}</div>
        <div><strong>Updates:</strong> ${summary.updates || 0}</div>
        <div><strong>Deletes:</strong> ${summary.deletes || 0}</div>
        <div><strong>Logins:</strong> ${summary.logins || 0}</div>
    `;
}

function getActionClass(action) {
    const classes = {
        'CREATE': 'badge-success',
        'UPDATE': 'badge-info',
        'DELETE': 'badge-danger',
        'LOGIN': 'badge-warning'
    };
    return classes[action] || 'badge-info';
}
