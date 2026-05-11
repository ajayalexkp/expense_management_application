"""
Expenses router.

Endpoints:
    POST /expenses/                        -- Create a new expense (protected).
    GET  /expenses/                        -- List all expenses (protected).
    GET  /expenses/month/{year}/{month}/   -- Filter expenses by year and month.
    GET  /expenses/week/{year}/{week}/     -- Filter expenses by ISO week number.
    GET  /expenses/day/{year}/{month}/{day}/ -- Filter expenses by specific day.
    GET  /expenses/category/{category}/   -- Filter expenses by category.
"""

from fastapi import APIRouter, Depends, HTTPException, Path, status
from sqlalchemy import select, extract
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_db
from models import Expense
from schemas import ExpenseCreate, ExpenseResponse, ExpenseListResponse
from auth_utils import get_current_user
from user_model import User

router = APIRouter(prefix="/expenses")


# ---------------------------------------------------------------------------
# Helper
# ---------------------------------------------------------------------------

def _to_response_list(expenses: list[Expense]) -> ExpenseListResponse:
    """Convert a list of ORM Expense objects to the list response schema."""
    return ExpenseListResponse(
        expenses=[ExpenseResponse.from_orm_model(e) for e in expenses],
        total_count=len(expenses),
    )


# ---------------------------------------------------------------------------
# Create
# ---------------------------------------------------------------------------

@router.post(
    "/",
    response_model=ExpenseResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new expense",
)
async def create_expense(
    payload: ExpenseCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),  # 🔒 Protected
):
    """
    Create a new expense record.

    **Authentication required** — include a Bearer token in the header.

    - **name**: Descriptive name (e.g., "Lunch at Café").
    - **amount**: Positive monetary value.
    - **category**: Category label (e.g., "Food", "Travel").
    """
    expense = Expense(
        name=payload.name,
        amount=payload.amount,
        category=payload.category,
    )
    db.add(expense)
    await db.flush()
    await db.refresh(expense)
    return ExpenseResponse.from_orm_model(expense)


# ---------------------------------------------------------------------------
# Read all
# ---------------------------------------------------------------------------

@router.get(
    "/",
    response_model=ExpenseListResponse,
    summary="Retrieve all expenses",
)
async def get_expenses(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),  # 🔒 Protected
):
    """
    Return a list of **all** recorded expenses, sorted by creation date (newest first).

    **Authentication required.**
    """
    result = await db.execute(
        select(Expense).order_by(Expense.created_at.desc())
    )
    expenses = result.scalars().all()
    return _to_response_list(list(expenses))


# ---------------------------------------------------------------------------
# Filter by month
# ---------------------------------------------------------------------------

@router.get(
    "/month/{year}/{month}/",
    response_model=ExpenseListResponse,
    summary="Filter expenses by month",
)
async def get_expenses_by_month(
    year: int = Path(..., ge=2000, le=9999, description="4-digit year"),
    month: int = Path(..., ge=1, le=12, description="Month number (1–12)"),
    db: AsyncSession = Depends(get_db),
):
    """
    Return all expenses that fall within the specified **year** and **month**.
    """
    result = await db.execute(
        select(Expense)
        .where(extract("year", Expense.created_at) == year)
        .where(extract("month", Expense.created_at) == month)
        .order_by(Expense.created_at.desc())
    )
    return _to_response_list(list(result.scalars().all()))


# ---------------------------------------------------------------------------
# Filter by ISO week
# ---------------------------------------------------------------------------

@router.get(
    "/week/{year}/{week}/",
    response_model=ExpenseListResponse,
    summary="Filter expenses by ISO week number",
)
async def get_expenses_by_week(
    year: int = Path(..., ge=2000, le=9999, description="4-digit year"),
    week: int = Path(..., ge=1, le=53, description="ISO week number (1–53)"),
    db: AsyncSession = Depends(get_db),
):
    """
    Return all expenses that fall within the specified ISO **week** of the given **year**.
    """
    result = await db.execute(
        select(Expense)
        .where(extract("year", Expense.created_at) == year)
        .where(extract("week", Expense.created_at) == week)
        .order_by(Expense.created_at.desc())
    )
    return _to_response_list(list(result.scalars().all()))


# ---------------------------------------------------------------------------
# Filter by day
# ---------------------------------------------------------------------------

@router.get(
    "/day/{year}/{month}/{day}/",
    response_model=ExpenseListResponse,
    summary="Filter expenses by a specific day",
)
async def get_expenses_by_day(
    year: int = Path(..., ge=2000, le=9999, description="4-digit year"),
    month: int = Path(..., ge=1, le=12, description="Month number (1–12)"),
    day: int = Path(..., ge=1, le=31, description="Day of the month (1–31)"),
    db: AsyncSession = Depends(get_db),
):
    """
    Return all expenses recorded on the specified **date**.
    """
    result = await db.execute(
        select(Expense)
        .where(extract("year", Expense.created_at) == year)
        .where(extract("month", Expense.created_at) == month)
        .where(extract("day", Expense.created_at) == day)
        .order_by(Expense.created_at.desc())
    )
    return _to_response_list(list(result.scalars().all()))


# ---------------------------------------------------------------------------
# Filter by category
# ---------------------------------------------------------------------------

@router.get(
    "/category/{category}/",
    response_model=ExpenseListResponse,
    summary="Filter expenses by category",
)
async def get_expenses_by_category(
    category: str = Path(..., description="Category name (case-insensitive)"),
    db: AsyncSession = Depends(get_db),
):
    """
    Return all expenses belonging to the specified **category**.

    The comparison is case-insensitive.
    """
    result = await db.execute(
        select(Expense)
        .where(Expense.category.ilike(category))
        .order_by(Expense.created_at.desc())
    )
    return _to_response_list(list(result.scalars().all()))