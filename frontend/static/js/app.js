const API_BASE = '/api';
let currentUser = null;
let authToken = null;

function getToken() {
    return localStorage.getItem('token');
}

function setToken(token) {
    localStorage.setItem('token', token);
    authToken = token;
}

function removeToken() {
    localStorage.removeItem('token');
    authToken = null;
}

function getCurrentUser() {
    const user = localStorage.getItem('currentUser');
    return user ? JSON.parse(user) : null;
}

function setCurrentUser(user) {
    localStorage.setItem('currentUser', JSON.stringify(user));
    currentUser = user;
}

async function apiRequest(endpoint, options = {}) {
    const token = getToken();
    const headers = {
        'Content-Type': 'application/json',
        ...(token && { 'Authorization': `Bearer ${token}` }),
        ...options.headers
    };

    try {
        const response = await fetch(`${API_BASE}${endpoint}`, {
            ...options,
            headers
        });

        if (response.status === 401) {
            removeToken();
            showLogin();
            throw new Error('Unauthorized');
        }

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || 'Request failed');
        }

        return data;
    } catch (error) {
        console.error('API Error:', error);
        throw error;
    }
}

async function login(username, password) {
    const formData = new FormData();
    formData.append('username', username);
    formData.append('password', password);

    const response = await fetch(`${API_BASE}/auth/login`, {
        method: 'POST',
        body: formData
    });

    const data = await response.json();

    if (!response.ok) {
        throw new Error(data.detail || 'Login failed');
    }

    setToken(data.access_token);
    setCurrentUser(data.user);
    return data;
}

async function register(userData) {
    const response = await fetch(`${API_BASE}/auth/register`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify(userData)
    });

    const data = await response.json();

    if (!response.ok) {
        throw new Error(data.detail || 'Registration failed');
    }

    return data;
}

function logout() {
    removeToken();
    localStorage.removeItem('currentUser');
    currentUser = null;
    showLogin();
}

function showLogin() {
    window.location.href = '/login.html';
}

function checkAuth() {
    const token = getToken();
    if (!token) {
        window.location.href = '/login.html';
    }
}

function setCurrentPageUser() {
    const user = getCurrentUser();
    if (user) {
        const userNameEl = document.getElementById('user-name');
        const userRoleEl = document.getElementById('user-role');
        if (userNameEl) userNameEl.textContent = user.full_name || user.username;
        if (userRoleEl) userRoleEl.textContent = user.role;
    }
}

function showDashboard() {
    const loginPage = document.getElementById('login-page');
    const registerPage = document.getElementById('register-page');
    const dashboardPage = document.getElementById('dashboard-page');
    
    if (loginPage) loginPage.style.display = 'none';
    if (registerPage) registerPage.style.display = 'none';
    if (dashboardPage) dashboardPage.style.display = 'flex';
}

function toggleSidebar() {
    const sidebar = document.getElementById('app-sidebar');
    const mainContent = document.querySelector('.main-content');
    const footer = document.querySelector('.app-footer');
    
    if (!sidebar) return;
    
    // Check if we're on mobile (max-width: 768px)
    const isMobile = window.innerWidth <= 768;
    
    if (isMobile) {
        // On mobile, toggle mobile-open class
        sidebar.classList.toggle('mobile-open');
    } else {
        // On desktop, toggle collapsed class
        sidebar.classList.toggle('collapsed');
        if (mainContent) mainContent.classList.toggle('expanded');
        if (footer) footer.classList.toggle('expanded');
    }
}

function toggleUserMenu() {
    const userMenu = document.getElementById('user-menu');
    if (userMenu) userMenu.classList.toggle('active');
}

async function showNotifications() {
    try {
        const alerts = await apiRequest('/ai/smart-alerts');
        
        const modal = document.createElement('div');
        modal.className = 'modal';
        modal.style.display = 'flex';
        
        const getPriorityIcon = (priority) => {
            if (priority === 'high') return { icon: 'exclamation-triangle', color: '#e74c3c' };
            if (priority === 'medium') return { icon: 'exclamation-circle', color: '#f39c12' };
            return { icon: 'info-circle', color: '#3498db' };
        };
        
        const alertsHTML = alerts.length > 0 ? alerts.map(alert => {
            const priority = getPriorityIcon(alert.priority);
            return `
                <div class="smart-alert-item ${alert.priority}-priority">
                    <div class="alert-header">
                        <i class="fas fa-${priority.icon}" style="color: ${priority.color};"></i>
                        <h4>${alert.alert_type.replace(/_/g, ' ').toUpperCase()}</h4>
                        <span class="priority-badge ${alert.priority}">${alert.priority.toUpperCase()}</span>
                    </div>
                    <p class="alert-message">${alert.message}</p>
                    ${alert.action_items && alert.action_items.length > 0 ? `
                        <div class="alert-actions">
                            <strong>Action Items:</strong>
                            <ul>
                                ${alert.action_items.map(item => `<li>${item}</li>`).join('')}
                            </ul>
                        </div>
                    ` : ''}
                </div>
            `;
        }).join('') : '<div class="empty-state">No alerts at this time. Your business is running smoothly!</div>';
        
        modal.innerHTML = `
            <div class="modal-content" style="max-width: 800px;">
                <div class="modal-header">
                    <h2><i class="fas fa-bell"></i> AI Smart Business Alerts</h2>
                    <button class="close-modal" onclick="this.closest('.modal').remove()">&times;</button>
                </div>
                <div class="modal-body">
                    <div class="smart-alerts-container">
                        ${alertsHTML}
                    </div>
                </div>
                <div class="action-buttons">
                    <button class="btn btn-primary" onclick="this.closest('.modal').remove()">Close</button>
                    <button class="btn btn-secondary" onclick="this.closest('.modal').remove(); showNotifications();">
                        <i class="fas fa-sync"></i> Refresh
                    </button>
                </div>
            </div>
        `;
        
        document.body.appendChild(modal);
        
    } catch (error) {
        showAlert('Failed to load smart alerts: ' + error.message, 'error');
    }
}

function showProfile() {
    showAlert('Profile management coming soon!', 'info');
}

function showSettings() {
    showPage('taxes-page');
    if (typeof loadTaxes === 'function') loadTaxes();
}

function showHelp() {
    showAlert('Help Center: Contact support@accountingpro.com for assistance', 'info');
}

function showDocumentation() {
    showAlert('Documentation: Visit our online docs at docs.accountingpro.com', 'info');
}

function showContact() {
    showAlert('Contact Us: Email support@accountingpro.com or call 1-800-ACCOUNT', 'info');
}

function showPage(pageId) {
    document.querySelectorAll('.page').forEach(page => {
        page.classList.remove('active');
    });
    
    const targetPage = document.getElementById(pageId);
    if (targetPage) {
        targetPage.classList.add('active');
    }
    
    document.querySelectorAll('.nav-link').forEach(link => {
        link.classList.remove('active');
    });
    
    const activeLink = document.querySelector(`[data-page="${pageId}"]`);
    if (activeLink) {
        activeLink.classList.add('active');
    }
}

function showModal(modalId) {
    const modal = document.getElementById(modalId);
    if (modal) {
        modal.classList.add('active');
    }
}

function closeModal(modalId) {
    const modal = document.getElementById(modalId);
    if (modal) {
        modal.classList.remove('active');
    }
}

function formatCurrency(amount) {
    return new Intl.NumberFormat('en-US', {
        style: 'currency',
        currency: 'USD'
    }).format(amount);
}

function formatDate(dateString) {
    return new Date(dateString).toLocaleDateString('en-US', {
        year: 'numeric',
        month: 'short',
        day: 'numeric'
    });
}

function showAlert(message, type = 'info') {
    const alertDiv = document.createElement('div');
    alertDiv.className = `alert alert-${type}`;
    alertDiv.textContent = message;
    
    const container = document.querySelector('.main-content');
    if (container) {
        container.insertBefore(alertDiv, container.firstChild);
        
        setTimeout(() => {
            alertDiv.remove();
        }, 5000);
    }
}

function initializeAuth() {
    const token = getToken();
    const user = getCurrentUser();
    
    if (token && user) {
        currentUser = user;
        authToken = token;
        showDashboard();
        loadDashboard();
    }
}

async function loadDashboard() {
    try {
        const user = getCurrentUser();
        if (user) {
            document.getElementById('user-name').textContent = user.full_name || user.username;
            document.getElementById('user-role').textContent = user.role;
        }

        const metrics = await apiRequest('/dashboard/metrics');
        
        document.getElementById('total-sales').textContent = formatCurrency(metrics.total_sales);
        document.getElementById('total-expenses').textContent = formatCurrency(metrics.total_expenses);
        document.getElementById('total-profit').textContent = formatCurrency(metrics.total_profit);
        document.getElementById('stock-value').textContent = formatCurrency(metrics.stock_value);
        document.getElementById('low-stock-count').textContent = metrics.low_stock_count;
        document.getElementById('total-customers').textContent = metrics.total_customers;
        document.getElementById('total-suppliers').textContent = metrics.total_suppliers;
        document.getElementById('pending-invoices').textContent = metrics.pending_invoices;

        displayRecentTransactions(metrics.recent_transactions);
        displayTopProducts(metrics.top_products);
    } catch (error) {
        console.error('Error loading dashboard:', error);
        showAlert('Error loading dashboard data', 'error');
    }
}

function displayRecentTransactions(transactions) {
    const tbody = document.getElementById('recent-transactions');
    if (!tbody) return;

    tbody.innerHTML = transactions.map(t => `
        <tr>
            <td>${formatDate(t.transaction_date)}</td>
            <td>${t.description || '-'}</td>
            <td><span class="badge ${t.type === 'INCOME' ? 'badge-success' : 'badge-danger'}">${t.type}</span></td>
            <td class="text-right">${formatCurrency(t.amount)}</td>
        </tr>
    `).join('');
}

function displayTopProducts(products) {
    const tbody = document.getElementById('top-products');
    if (!tbody) return;

    tbody.innerHTML = products.map(p => `
        <tr>
            <td>${p.name}</td>
            <td>${p.sku}</td>
            <td>${p.quantity}</td>
            <td class="text-right">${formatCurrency(p.unit_price)}</td>
        </tr>
    `).join('');
}

document.addEventListener('click', (e) => {
    if (e.target.classList.contains('close-modal') || e.target.classList.contains('modal')) {
        const modal = e.target.closest('.modal');
        if (modal) {
            modal.classList.remove('active');
        }
    }
    
    // Close mobile sidebar when clicking outside
    const sidebar = document.getElementById('app-sidebar');
    const menuToggle = document.querySelector('.menu-toggle');
    const isMobile = window.innerWidth <= 768;
    
    if (sidebar && isMobile && sidebar.classList.contains('mobile-open')) {
        if (!sidebar.contains(e.target) && (!menuToggle || !menuToggle.contains(e.target))) {
            sidebar.classList.remove('mobile-open');
        }
    }
});

// Close mobile sidebar when clicking navigation links
document.addEventListener('DOMContentLoaded', () => {
    const navLinks = document.querySelectorAll('.nav-link');
    navLinks.forEach(link => {
        link.addEventListener('click', () => {
            const sidebar = document.getElementById('app-sidebar');
            const isMobile = window.innerWidth <= 768;
            if (sidebar && isMobile && sidebar.classList.contains('mobile-open')) {
                sidebar.classList.remove('mobile-open');
            }
        });
    });
});
