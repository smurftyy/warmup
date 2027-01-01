from fastapi import APIRouter, FastAPI

# Importing app.db here makes a missing or invalid DATABASE_URL fail at startup.
from app import db as db
from app.routers import health

app = FastAPI(title="Warm-Up API")

api = APIRouter(prefix="/api")
api.include_router(health.router)

app.include_router(api)
