"""FastAPI application entry point with catalog and auth routers."""

from fastapi import FastAPI
from app.catalog.router import router as catalog_router
from app.users.router import router as user_router


app = FastAPI()

app.include_router(catalog_router)
app.include_router(user_router)
