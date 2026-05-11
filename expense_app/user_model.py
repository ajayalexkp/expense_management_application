"""
User ORM model for OAuth2 authentication.
"""

from sqlalchemy import Column, Integer, String
from database import Base


class User(Base):
    """
    ORM model for application users.

    Attributes:
        id              -- Auto-incremented primary key.
        username        -- Unique username for login.
        hashed_password -- Bcrypt-hashed password.
    """

    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    username = Column(String(50), unique=True, nullable=False, index=True)
    hashed_password = Column(String(255), nullable=False)