async function loadAnalytics() {
    const page = document.getElementById('analytics-page');
    page.innerHTML = `
        <div class="card">
            <div class="card-header">
                <h2><i class="fas fa-chart-bar"></i> Analytics & Insights</h2>
            </div>
            
            <div class="stats-grid">
                <div class="stat-card">
                    <h3>Sales Trends</h3>
                    <div id="sales-trend-data" class="loading">Loading...</div>
                </div>
                <div class="stat-card">
                    <h3>Expense Trends</h3>
                    <div id="expense-trend-data" class="loading">Loading...</div>
                </div>
                <div class="stat-card">
                    <h3>Profit Margin</h3>
                    <div id="profit-margin-data" class="loading">Loading...</div>
                </div>
                <div class="stat-card">
                    <h3>Sales Forecast</h3>
                    <div id="sales-forecast-data" class="loading">Loading...</div>
                </div>
            </div>

            <div class="grid-2">
                <div class="card">
                    <h3>Top Products by Revenue</h3>
                    <div class="table-container">
                        <table>
                            <thead>
                                <tr>
                                    <th>Product</th>
                                    <th>Revenue</th>
                                    <th>Units Sold</th>
                                </tr>
                            </thead>
                            <tbody id="top-products-analytics">
                                <tr><td colspan="3" class="loading">Loading...</td></tr>
                            </tbody>
                        </table>
                    </div>
                </div>

                <div class="card">
                    <h3>Sales by Category</h3>
                    <div id="sales-by-category" class="loading">Loading...</div>
                </div>
            </div>

            <div class="grid-2">
                <div class="card">
                    <h3>Invoice Summary</h3>
                    <div id="invoice-summary" class="loading">Loading...</div>
                </div>

                <div class="card">
                    <h3>Expenses by Category</h3>
                    <div id="expenses-by-category" class="loading">Loading...</div>
                </div>
            </div>

            <div class="card">
                <div class="card-header">
                    <h3><i class="fas fa-money-bill-wave"></i> AI Cash Flow Forecast</h3>
                    <button class="btn btn-primary" onclick="loadCashFlowForecast()">
                        <i class="fas fa-sync"></i> Generate Forecast
                    </button>
                </div>
                <div id="cash-flow-forecast" class="loading" style="min-height: 200px; display: flex; align-items: center; justify-content: center;">
                    <p>Click "Generate Forecast" to see AI-powered cash flow predictions</p>
                </div>
            </div>
        </div>
    `;

    try {
        const [salesTrend, expenseTrend, profitMargin, salesForecast, topProducts, salesByCategory, invoiceSummary, expensesByCategory] = await Promise.all([
            apiRequest('/analytics/sales-trend'),
            apiRequest('/analytics/expense-trend'),
            apiRequest('/analytics/profit-margin'),
            apiRequest('/analytics/sales-forecast'),
            apiRequest('/analytics/top-products'),
            apiRequest('/analytics/sales-by-category'),
            apiRequest('/analytics/invoice-summary'),
            apiRequest('/analytics/expenses-by-category')
        ]);

        document.getElementById('sales-trend-data').innerHTML = `<div class="stat-value">${formatCurrency(salesTrend.total || 0)}</div><div class="stat-label">Total Sales</div>`;
        document.getElementById('expense-trend-data').innerHTML = `<div class="stat-value">${formatCurrency(expenseTrend.total || 0)}</div><div class="stat-label">Total Expenses</div>`;
        document.getElementById('profit-margin-data').innerHTML = `<div class="stat-value">${(profitMargin.margin || 0).toFixed(2)}%</div><div class="stat-label">Profit Margin</div>`;
        document.getElementById('sales-forecast-data').innerHTML = `<div class="stat-value">${formatCurrency(salesForecast.forecast || 0)}</div><div class="stat-label">Forecasted Sales</div>`;

        const topProductsTbody = document.getElementById('top-products-analytics');
        if (topProducts.length > 0) {
            topProductsTbody.innerHTML = topProducts.map(p => `
                <tr>
                    <td>${p.product_name}</td>
                    <td class="text-right">${formatCurrency(p.revenue)}</td>
                    <td>${p.units_sold}</td>
                </tr>
            `).join('');
        } else {
            topProductsTbody.innerHTML = '<tr><td colspan="3" class="empty-state">No data available</td></tr>';
        }

        document.getElementById('sales-by-category').innerHTML = salesByCategory.length > 0 
            ? salesByCategory.map(s => `<div><strong>${s.category}:</strong> ${formatCurrency(s.total)}</div>`).join('')
            : '<div class="empty-state">No data available</div>';

        document.getElementById('invoice-summary').innerHTML = `
            <div><strong>Total Invoices:</strong> ${invoiceSummary.total_invoices || 0}</div>
            <div><strong>Paid:</strong> ${invoiceSummary.paid || 0}</div>
            <div><strong>Pending:</strong> ${invoiceSummary.pending || 0}</div>
            <div><strong>Overdue:</strong> ${invoiceSummary.overdue || 0}</div>
        `;

        document.getElementById('expenses-by-category').innerHTML = expensesByCategory.length > 0
            ? expensesByCategory.map(e => `<div><strong>${e.category}:</strong> ${formatCurrency(e.total)}</div>`).join('')
            : '<div class="empty-state">No data available</div>';

    } catch (error) {
        showAlert('Error loading analytics: ' + error.message, 'error');
    }
}

async function loadCashFlowForecast() {
    const container = document.getElementById('cash-flow-forecast');
    container.innerHTML = '<div style="text-align: center; padding: 40px;"><i class="fas fa-spinner fa-spin fa-2x"></i><br><br>AI is forecasting cash flow...</div>';
    
    try {
        const forecast = await apiRequest('/ai/cash-flow-forecast');
        
        const getTrendIcon = (trend) => {
            if (trend === 'growing' || trend === 'positive') return '<i class="fas fa-arrow-up" style="color: #27ae60;"></i>';
            if (trend === 'declining' || trend === 'negative') return '<i class="fas fa-arrow-down" style="color: #e74c3c;"></i>';
            return '<i class="fas fa-minus" style="color: #f39c12;"></i>';
        };
        
        container.innerHTML = `
            <div class="cash-flow-content">
                <div class="forecast-periods">
                    <div class="forecast-period">
                        <h4>30 Days</h4>
                        <div class="period-value ${forecast.next_30_days >= 0 ? 'positive' : 'negative'}">
                            ${formatCurrency(forecast.next_30_days)}
                        </div>
                    </div>
                    <div class="forecast-period">
                        <h4>60 Days</h4>
                        <div class="period-value ${forecast.next_60_days >= 0 ? 'positive' : 'negative'}">
                            ${formatCurrency(forecast.next_60_days)}
                        </div>
                    </div>
                    <div class="forecast-period">
                        <h4>90 Days</h4>
                        <div class="period-value ${forecast.next_90_days >= 0 ? 'positive' : 'negative'}">
                            ${formatCurrency(forecast.next_90_days)}
                        </div>
                    </div>
                    <div class="forecast-trend">
                        <h4>Trend</h4>
                        <div class="trend-value">
                            ${getTrendIcon(forecast.trend)} ${forecast.trend.toUpperCase()}
                        </div>
                    </div>
                </div>
                
                ${forecast.insights.length > 0 ? `
                <div class="forecast-section">
                    <h4><i class="fas fa-lightbulb"></i> AI Insights</h4>
                    <ul class="forecast-list">
                        ${forecast.insights.map(insight => `<li>${insight}</li>`).join('')}
                    </ul>
                </div>
                ` : ''}
                
                ${forecast.warnings.length > 0 ? `
                <div class="forecast-section warnings">
                    <h4><i class="fas fa-exclamation-triangle"></i> Warnings & Recommendations</h4>
                    <ul class="forecast-list">
                        ${forecast.warnings.map(warning => `<li>${warning}</li>`).join('')}
                    </ul>
                </div>
                ` : ''}
            </div>
        `;
        
    } catch (error) {
        container.innerHTML = `
            <div class="error-state">
                <i class="fas fa-exclamation-circle"></i>
                <p>Failed to load cash flow forecast: ${error.message}</p>
            </div>
        `;
        showAlert('Cash flow forecast failed: ' + error.message, 'error');
    }
}
