async function loadAIInsights() {
    const page = document.getElementById('ai-insights-page');
    page.innerHTML = `
        <div class="card">
            <div class="card-header">
                <h2><i class="fas fa-robot"></i> AI-Powered Financial Analysis</h2>
                <button class="btn btn-primary" onclick="refreshInsights()">
                    <i class="fas fa-sync"></i> Refresh Insights
                </button>
            </div>
            <div id="insights-container" class="loading">
                <p style="text-align: center; padding: 40px;">
                    <i class="fas fa-spinner fa-spin fa-3x"></i>
                    <br><br>AI is analyzing your financial data...
                </p>
            </div>
        </div>
    `;

    await fetchInsights();
}

async function fetchInsights() {
    try {
        const insights = await apiRequest('/ai/financial-insights');
        displayInsights(insights);
    } catch (error) {
        document.getElementById('insights-container').innerHTML = `
            <div class="alert alert-danger">
                <i class="fas fa-exclamation-triangle"></i>
                Failed to load AI insights: ${error.message}
            </div>
        `;
    }
}

function displayInsights(data) {
    const container = document.getElementById('insights-container');
    container.className = 'insights-grid';
    
    container.innerHTML = `
        <div class="insight-section">
            <div class="insight-header">
                <i class="fas fa-lightbulb"></i>
                <h3>Key Insights</h3>
            </div>
            <div class="insight-content">
                ${data.insights.map(insight => `
                    <div class="insight-item">
                        <i class="fas fa-check-circle"></i>
                        <p>${insight}</p>
                    </div>
                `).join('')}
            </div>
        </div>

        <div class="insight-section">
            <div class="insight-header">
                <i class="fas fa-clipboard-list"></i>
                <h3>Recommendations</h3>
            </div>
            <div class="insight-content">
                ${data.recommendations.map(rec => `
                    <div class="insight-item recommendation">
                        <i class="fas fa-arrow-right"></i>
                        <p>${rec}</p>
                    </div>
                `).join('')}
            </div>
        </div>

        <div class="insight-section">
            <div class="insight-header">
                <i class="fas fa-exclamation-triangle"></i>
                <h3>Risk Factors</h3>
            </div>
            <div class="insight-content">
                ${data.risk_factors.map(risk => `
                    <div class="insight-item risk">
                        <i class="fas fa-shield-alt"></i>
                        <p>${risk}</p>
                    </div>
                `).join('')}
            </div>
        </div>

        <div class="insight-section">
            <div class="insight-header">
                <i class="fas fa-star"></i>
                <h3>Opportunities</h3>
            </div>
            <div class="insight-content">
                ${data.opportunities.map(opp => `
                    <div class="insight-item opportunity">
                        <i class="fas fa-rocket"></i>
                        <p>${opp}</p>
                    </div>
                `).join('')}
            </div>
        </div>
    `;
}

async function refreshInsights() {
    const container = document.getElementById('insights-container');
    container.className = 'loading';
    container.innerHTML = `
        <p style="text-align: center; padding: 40px;">
            <i class="fas fa-spinner fa-spin fa-3x"></i>
            <br><br>AI is re-analyzing your financial data...
        </p>
    `;
    await fetchInsights();
}
