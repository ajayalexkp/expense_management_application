"""
SQLAlchemy ORM models for the Expense Management application.
"""

from datetime import datetime, timezone

from sqlalchemy import Column, Integer, String, Float, DateTime
from sqlalchemy.sql import func

from database import Base


class Expense(Base):
    """
    ORM model representing a single expense record.

    Attributes:
        id          -- Auto-incremented primary key (used as expense_id in responses).
        name        -- Descriptive name of the expense.
        amount      -- Monetary amount of the expense.
        category    -- Category the expense belongs to (e.g., Food, Travel).
        created_at  -- Timestamp when the expense was created (UTC, auto-set).
    """

    __tablename__ = "expenses"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String(255), nullable=False, index=True)
    amount = Column(Float, nullable=False)
    category = Column(String(100), nullable=False, index=True)
    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )


class Salary(Base):
    """
    ORM model for storing salary entries.
    Used to calculate the remaining amount (salary - total expenses).

    Attributes:
        id      -- Auto-incremented primary key.
        amount  -- Salary amount.
    """

    __tablename__ = "salaries"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    amount = Column(Float, nullable=False)