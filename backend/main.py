from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.openapi.utils import get_openapi
from backend.utils.database import Base, engine
from backend.routes import (
    auth_router,
    customers_router,
    suppliers_router,
    products_router,
    transactions_router,
    invoices_router,
    purchases_router,
    reports_router,
    dashboard_router,
    payments_router,
    taxes_router,
    recurring_invoices_router,
    currencies_router,
    bank_accounts_router,
    budgets_router,
    assets_router,
    warehouses_router,
    analytics_router,
    barcodes_router,
    audit_logs_router,
    batch_operations_router,
    ai_features_router,
)

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Finventory",
    description="""
    ## 🎉 Finventory - Enterprise Finance & Inventory Management API

    A comprehensive, production-ready RESTful API for managing all aspects of finance and inventory operations.

    ### 🚀 Key Features

    * **Financial Management**: Complete accounting with multi-currency support, tax management, and bank reconciliation
    * **Inventory Control**: Multi-warehouse inventory tracking with barcode/QR code generation
    * **Sales & Invoicing**: Automated invoicing with recurring billing capabilities
    * **Purchase Management**: Supplier management and purchase order tracking
    * **Analytics & Reporting**: Advanced analytics with predictive forecasting
    * **Audit & Compliance**: Comprehensive audit trail and activity logging
    * **Batch Operations**: Bulk import/export capabilities for efficient data management
    * **AI-Powered Features**: Intelligent transaction categorization, product descriptions, financial insights, and business assistant

    ### 📚 Authentication

    All API endpoints (except /login and /health) require JWT authentication. 
    
    1. Obtain a token by calling `/api/auth/login` with your credentials
    2. Include the token in subsequent requests: `Authorization: Bearer <token>`

    ### 🔗 Useful Links

    * **Health Check**: `/health` - System health status
    * **API Documentation**: `/docs` - Interactive API documentation (you're here!)
    * **Alternative Docs**: `/redoc` - Alternative documentation view
    """,
    version="2.0.0",
    contact={
        "name": "API Support",
        "email": "support@example.com",
    },
    license_info={
        "name": "MIT License",
        "url": "https://opensource.org/licenses/MIT",
    },
    openapi_tags=[
        {"name": "Authentication", "description": "User authentication and authorization"},
        {"name": "Dashboard", "description": "Dashboard metrics and summary data"},
        {"name": "Customers", "description": "Customer management operations"},
        {"name": "Suppliers", "description": "Supplier management operations"},
        {"name": "Products", "description": "Product and inventory operations"},
        {"name": "Transactions", "description": "Financial transaction management"},
        {"name": "Invoices", "description": "Invoice creation and management"},
        {"name": "Purchases", "description": "Purchase order management"},
        {"name": "Payments", "description": "Payment tracking and processing"},
        {"name": "Recurring Invoices", "description": "Automated recurring billing"},
        {"name": "Taxes", "description": "Tax rate configuration and management"},
        {"name": "Currencies", "description": "Multi-currency support"},
        {"name": "Bank Accounts", "description": "Bank account and reconciliation"},
        {"name": "Budgets", "description": "Budget planning and tracking"},
        {"name": "Fixed Assets", "description": "Asset tracking and depreciation"},
        {"name": "Warehouses", "description": "Multi-warehouse inventory management"},
        {"name": "Analytics", "description": "Advanced analytics and forecasting"},
        {"name": "Barcodes", "description": "Barcode and QR code generation"},
        {"name": "Audit Logs", "description": "Activity logging and compliance"},
        {"name": "Batch Operations", "description": "Bulk import/export operations"},
        {"name": "Reports", "description": "Financial and inventory reporting"},
        {"name": "AI Features", "description": "AI-powered insights and automation"},
    ]
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router)
app.include_router(customers_router)
app.include_router(suppliers_router)
app.include_router(products_router)
app.include_router(transactions_router)
app.include_router(invoices_router)
app.include_router(purchases_router)
app.include_router(reports_router)
app.include_router(dashboard_router)
app.include_router(payments_router)
app.include_router(taxes_router)
app.include_router(recurring_invoices_router)
app.include_router(currencies_router)
app.include_router(bank_accounts_router)
app.include_router(budgets_router)
app.include_router(assets_router)
app.include_router(warehouses_router)
app.include_router(analytics_router)
app.include_router(barcodes_router)
app.include_router(audit_logs_router)
app.include_router(batch_operations_router)
app.include_router(ai_features_router)

app.mount("/static", StaticFiles(directory="frontend/static"), name="static")

@app.get("/")
async def root():
    return FileResponse("frontend/templates/login.html")

@app.get("/login.html")
async def login():
    return FileResponse("frontend/templates/login.html")

@app.get("/register.html")
async def register():
    return FileResponse("frontend/templates/register.html")

@app.get("/dashboard.html")
async def dashboard():
    return FileResponse("frontend/templates/dashboard.html")

@app.get("/customers.html")
async def customers():
    return FileResponse("frontend/templates/customers.html")

@app.get("/suppliers.html")
async def suppliers():
    return FileResponse("frontend/templates/suppliers.html")

@app.get("/products.html")
async def products():
    return FileResponse("frontend/templates/products.html")

@app.get("/invoices.html")
async def invoices():
    return FileResponse("frontend/templates/invoices.html")

@app.get("/payments.html")
async def payments():
    return FileResponse("frontend/templates/payments.html")

@app.get("/recurring-invoices.html")
async def recurring_invoices():
    return FileResponse("frontend/templates/recurring-invoices.html")

@app.get("/purchases.html")
async def purchases():
    return FileResponse("frontend/templates/purchases.html")

@app.get("/warehouses.html")
async def warehouses():
    return FileResponse("frontend/templates/warehouses.html")

@app.get("/transactions.html")
async def transactions():
    return FileResponse("frontend/templates/transactions.html")

@app.get("/bank-accounts.html")
async def bank_accounts():
    return FileResponse("frontend/templates/bank-accounts.html")

@app.get("/budgets.html")
async def budgets():
    return FileResponse("frontend/templates/budgets.html")

@app.get("/assets.html")
async def assets():
    return FileResponse("frontend/templates/assets.html")

@app.get("/analytics.html")
async def analytics():
    return FileResponse("frontend/templates/analytics.html")

@app.get("/reports.html")
async def reports():
    return FileResponse("frontend/templates/reports.html")

@app.get("/audit-logs.html")
async def audit_logs():
    return FileResponse("frontend/templates/audit-logs.html")

@app.get("/taxes.html")
async def taxes():
    return FileResponse("frontend/templates/taxes.html")

@app.get("/currencies.html")
async def currencies():
    return FileResponse("frontend/templates/currencies.html")

@app.get("/ai-insights.html")
async def ai_insights():
    return FileResponse("frontend/templates/ai-insights.html")

@app.get("/ai-assistant.html")
async def ai_assistant():
    return FileResponse("frontend/templates/ai-assistant.html")

@app.get("/help-center.html")
async def help_center():
    return FileResponse("frontend/templates/help-center.html")

@app.get("/getting-started.html")
async def getting_started():
    return FileResponse("frontend/templates/getting-started.html")

@app.get("/user-guide.html")
async def user_guide():
    return FileResponse("frontend/templates/user-guide.html")

@app.get("/features-guide.html")
async def features_guide():
    return FileResponse("frontend/templates/features-guide.html")

@app.get("/faq.html")
async def faq():
    return FileResponse("frontend/templates/faq.html")

@app.get("/troubleshooting.html")
async def troubleshooting():
    return FileResponse("frontend/templates/troubleshooting.html")

@app.get("/common-issues.html")
async def common_issues():
    return FileResponse("frontend/templates/common-issues.html")

@app.get("/favicon.ico")
async def favicon():
    return FileResponse("frontend/static/favicon.svg", media_type="image/svg+xml")

@app.get("/health")
async def health():
    return {"status": "healthy"}

def custom_openapi():
    if app.openapi_schema:
        return app.openapi_schema
    
    openapi_schema = get_openapi(
        title=app.title,
        version=app.version,
        description=app.description,
        routes=app.routes,
    )
    
    openapi_schema["components"]["securitySchemes"] = {
        "BearerAuth": {
            "type": "http",
            "scheme": "bearer",
            "bearerFormat": "JWT",
            "description": "Enter your JWT token obtained from the /api/auth/login endpoint"
        }
    }
    
    for path in openapi_schema["paths"].values():
        for operation in path.values():
            if operation.get("tags") and "Authentication" not in operation.get("tags", []):
                operation["security"] = [{"BearerAuth": []}]
    
    app.openapi_schema = openapi_schema
    return app.openapi_schema

app.openapi = custom_openapi
