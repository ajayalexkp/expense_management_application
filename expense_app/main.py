"""
Expense Management Application
FastAPI-based REST API for tracking and managing personal expenses.
"""

from fastapi import FastAPI
from contextlib import asynccontextmanager

from database import engine, Base
from routers import expenses, totals, auth


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Create database tables on startup."""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield


app = FastAPI(
    title="Expense Management API",
    description=(
        "A REST API to track expenses, filter by date/category, "
        "and view financial summaries."
    ),
    version="1.0.0",
    lifespan=lifespan,
)

# Include routers
app.include_router(auth.router, tags=["Authentication"])
app.include_router(expenses.router, tags=["Expenses"])
app.include_router(totals.router, tags=["Totals"])


@app.get("/", tags=["Health"])
async def root():
    """Health check endpoint."""
    return {"message": "Expense Management API is running."}