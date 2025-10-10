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
)

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Accounting & Inventory Management System",
    description="""
    ## 🎉 Enterprise-Grade Accounting & Inventory Management API

    A comprehensive, production-ready RESTful API for managing all aspects of accounting and inventory operations.

    ### 🚀 Key Features

    * **Financial Management**: Complete accounting with multi-currency support, tax management, and bank reconciliation
    * **Inventory Control**: Multi-warehouse inventory tracking with barcode/QR code generation
    * **Sales & Invoicing**: Automated invoicing with recurring billing capabilities
    * **Purchase Management**: Supplier management and purchase order tracking
    * **Analytics & Reporting**: Advanced analytics with predictive forecasting
    * **Audit & Compliance**: Comprehensive audit trail and activity logging
    * **Batch Operations**: Bulk import/export capabilities for efficient data management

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

app.mount("/static", StaticFiles(directory="frontend/static"), name="static")

@app.get("/")
async def root():
    return FileResponse("frontend/templates/index.html")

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
