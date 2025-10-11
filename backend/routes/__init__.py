from .auth import router as auth_router
from .customers import router as customers_router
from .suppliers import router as suppliers_router
from .products import router as products_router
from .transactions import router as transactions_router
from .invoices import router as invoices_router
from .purchases import router as purchases_router
from .reports import router as reports_router
from .dashboard import router as dashboard_router
from .payments import router as payments_router
from .taxes import router as taxes_router
from .recurring_invoices import router as recurring_invoices_router
from .currencies import router as currencies_router
from .bank_accounts import router as bank_accounts_router
from .budgets import router as budgets_router
from .assets import router as assets_router
from .warehouses import router as warehouses_router
from .analytics import router as analytics_router
from .barcodes import router as barcodes_router
from .audit_logs import router as audit_logs_router
from .batch_operations import router as batch_operations_router
from .ai_features import router as ai_features_router

__all__ = [
    "auth_router",
    "customers_router",
    "suppliers_router",
    "products_router",
    "transactions_router",
    "invoices_router",
    "purchases_router",
    "reports_router",
    "dashboard_router",
    "payments_router",
    "taxes_router",
    "recurring_invoices_router",
    "currencies_router",
    "bank_accounts_router",
    "budgets_router",
    "assets_router",
    "warehouses_router",
    "analytics_router",
    "barcodes_router",
    "audit_logs_router",
    "batch_operations_router",
    "ai_features_router",
]
