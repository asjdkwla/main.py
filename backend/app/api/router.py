from fastapi import APIRouter
from app.api.health import router as health_router
from app.api.chat import router as chat_router
from app.api.agent_portal import router as agent_router
from app.api.admin import router as admin_router
from app.api.analytics import router as analytics_router
from app.api.feedback import router as feedback_router
from app.api.employee import router as employee_router
from app.api.knowledge import router as knowledge_router

api_router = APIRouter(prefix="/api")
api_router.include_router(health_router, tags=["health"])
api_router.include_router(chat_router, tags=["chat"])
api_router.include_router(agent_router, tags=["agent"])
api_router.include_router(admin_router, tags=["admin"])
api_router.include_router(analytics_router, tags=["analytics"])
api_router.include_router(feedback_router, tags=["feedback"])
api_router.include_router(employee_router, tags=["employee"])
api_router.include_router(knowledge_router, tags=["knowledge"])
