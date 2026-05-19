from fastapi import APIRouter
from app.adapters.api.v1.endpoints import health, auth, products, movements, clients, providers, quotes, sales, purchases, reports, config, audit, documentacion, notificaciones

api_router = APIRouter()

api_router.include_router(health.router, tags=["Health"])
api_router.include_router(auth.router, tags=["Authentication"])
api_router.include_router(products.router, tags=["Inventory - Products"])
api_router.include_router(movements.router, tags=["Inventory - Movements"])
api_router.include_router(clients.router, tags=["Clients"])
api_router.include_router(providers.router, tags=["Providers"])
api_router.include_router(quotes.router, tags=["Quotes"])
api_router.include_router(sales.router, tags=["Sales"])
api_router.include_router(purchases.router, tags=["Purchases"])
api_router.include_router(reports.router, tags=["Reports"])
api_router.include_router(config.router, tags=["Administrative"])
api_router.include_router(audit.router, tags=["Audit"])
api_router.include_router(documentacion.router, tags=["Export"])
api_router.include_router(notificaciones.router, tags=["Notifications"])
