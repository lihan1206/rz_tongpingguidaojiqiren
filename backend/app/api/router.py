from fastapi import APIRouter

from app.api import alerts, auth, commands, maintenance, overview, robots

api_router = APIRouter()
api_router.include_router(auth.router)
api_router.include_router(overview.router)
api_router.include_router(robots.router)
api_router.include_router(alerts.router)
api_router.include_router(commands.router)
api_router.include_router(maintenance.router)

