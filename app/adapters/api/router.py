from fastapi import APIRouter
from app.adapters.api.v1.endpoints import health, auth, products, movements

api_router = APIRouter()

api_router.include_router(health.router, prefix="/health", tags=["Health"])
api_router.include_router(auth.router, tags=["Authentication"])
api_router.include_router(products.router, tags=["Inventory - Products"])
api_router.include_router(movements.router, tags=["Inventory - Movements"])
