"""
Pydantic schemas for request validation and response serialization.
"""

from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field, field_validator


# ---------------------------------------------------------------------------
# Expense Schemas
# ---------------------------------------------------------------------------

class ExpenseCreate(BaseModel):
    """Schema for creating a new expense."""

    name: str = Field(..., min_length=1, max_length=255, description="Name of the expense")
    amount: float = Field(..., gt=0, description="Amount spent (must be positive)")
    category: str = Field(..., min_length=1, max_length=100, description="Expense category")

    @field_validator("name", "category")
    @classmethod
    def strip_whitespace(cls, v: str) -> str:
        """Remove leading/trailing whitespace from string fields."""
        return v.strip()


class ExpenseResponse(BaseModel):
    """Schema for returning a single expense in API responses."""

    expense_id: int = Field(..., description="Unique identifier for the expense")
    name: str
    amount: float
    category: str
    created_at: datetime

    model_config = {"from_attributes": True}

    @classmethod
    def from_orm_model(cls, obj) -> "ExpenseResponse":
        """Map ORM model fields to response schema (id → expense_id)."""
        return cls(
            expense_id=obj.id,
            name=obj.name,
            amount=obj.amount,
            category=obj.category,
            created_at=obj.created_at,
        )


class ExpenseListResponse(BaseModel):
    """Schema for returning a list of expenses."""

    expenses: List[ExpenseResponse]
    total_count: int


# ---------------------------------------------------------------------------
# Totals Schemas
# ---------------------------------------------------------------------------

class TotalsResponse(BaseModel):
    """Schema for the /totals/ endpoint response."""

    total_expense: float = Field(..., description="Sum of all recorded expenses")
    total_salary: float = Field(..., description="Sum of all recorded salaries")
    remaining_amount: float = Field(
        ..., description="Remaining amount after deducting expenses from salary"
    )


# ---------------------------------------------------------------------------
# Salary Schemas
# ---------------------------------------------------------------------------

class SalaryCreate(BaseModel):
    """Schema for adding a salary entry."""

    amount: float = Field(..., gt=0, description="Salary amount (must be positive)")


class SalaryResponse(BaseModel):
    """Schema for returning a salary entry."""

    id: int
    amount: float

    model_config = {"from_attributes": True}


# ---------------------------------------------------------------------------
# Auth Schemas
# ---------------------------------------------------------------------------

class Token(BaseModel):
    """Schema for the OAuth2 token response."""

    access_token: str
    token_type: str


class TokenData(BaseModel):
    """Schema for decoded token payload."""

    username: Optional[str] = None


class UserCreate(BaseModel):
    """Schema for user registration."""

    username: str = Field(..., min_length=3, max_length=50)
    password: str = Field(..., min_length=6)


class UserResponse(BaseModel):
    """Schema for returning user info."""

    id: int
    username: str

    model_config = {"from_attributes": True}