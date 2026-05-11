"""
Totals router.

Endpoints:
    GET  /totals/          -- Total expenses, total salary, remaining amount.
    POST /totals/salary/   -- Add a salary entry used in totals calculation.
"""

from fastapi import APIRouter, Depends, status
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_db
from models import Expense, Salary
from schemas import TotalsResponse, SalaryCreate, SalaryResponse

router = APIRouter(prefix="/totals")


@router.get(
    "/",
    response_model=TotalsResponse,
    summary="Get financial summary",
)
async def get_totals(db: AsyncSession = Depends(get_db)):
    """
    Return a financial summary:

    - **total_expense**: Sum of all recorded expenses.
    - **total_salary**: Sum of all recorded salary entries.
    - **remaining_amount**: `total_salary - total_expense`.
    """
    # Aggregate total expenses
    expense_result = await db.execute(select(func.coalesce(func.sum(Expense.amount), 0.0)))
    total_expense: float = expense_result.scalar_one()

    # Aggregate total salary
    salary_result = await db.execute(select(func.coalesce(func.sum(Salary.amount), 0.0)))
    total_salary: float = salary_result.scalar_one()

    remaining_amount = total_salary - total_expense

    return TotalsResponse(
        total_expense=round(total_expense, 2),
        total_salary=round(total_salary, 2),
        remaining_amount=round(remaining_amount, 2),
    )


@router.post(
    "/salary/",
    response_model=SalaryResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Add a salary entry",
)
async def add_salary(
    payload: SalaryCreate,
    db: AsyncSession = Depends(get_db),
):
    """
    Add a salary entry used in the financial summary calculation.

    - **amount**: Salary amount (must be positive).
    """
    salary = Salary(amount=payload.amount)
    db.add(salary)
    await db.flush()
    await db.refresh(salary)
    return salary