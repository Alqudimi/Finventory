from .auth import router as auth_router
from .customers import router as customers_router
from .suppliers import router as suppliers_router
from .products import router as products_router
from .transactions import router as transactions_router
from .invoices import router as invoices_router
from .purchases import router as purchases_router
from .reports import router as reports_router
from .dashboard import router as dashboard_router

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
]
