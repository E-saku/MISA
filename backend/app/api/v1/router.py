from fastapi import APIRouter
from app.api.v1.endpoints import auth, projects, uploads, dashboard, insights

router = APIRouter(prefix="/api/v1")

router.include_router(auth.router)
router.include_router(projects.router)
router.include_router(uploads.router)
router.include_router(dashboard.router)
router.include_router(insights.router)
