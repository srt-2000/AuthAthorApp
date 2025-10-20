"""
FastAPI application entry point.

This module creates and configures the FastAPI application
with all routers and middleware.
"""

from fastapi import FastAPI
from app.catalog.router import router as catalog_router
from app.users.router import router as user_router



app = FastAPI()

app.include_router(catalog_router)
app.include_router(user_router)