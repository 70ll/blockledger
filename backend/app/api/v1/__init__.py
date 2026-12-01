from fastapi import APIRouter

from app.api.achievements import router as achievements_router
from app.api.auth import router as auth_router
from app.api.budgets import router as budgets_router
from app.api.categories import router as categories_router
from app.api.history import router as history_router
from app.api.savings import router as savings_router
from app.api.statistics import router as statistics_router
from app.api.summary import router as summary_router
from app.api.transactions import router as transactions_router
from app.api.v1.health import router as health_router

router = APIRouter()
router.include_router(health_router)
router.include_router(auth_router)
router.include_router(categories_router)
router.include_router(transactions_router)
router.include_router(budgets_router)
router.include_router(summary_router)
router.include_router(achievements_router)
router.include_router(statistics_router)
router.include_router(savings_router)
router.include_router(history_router)
