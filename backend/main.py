from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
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

app = FastAPI(title="Accounting & Inventory Management System")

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
