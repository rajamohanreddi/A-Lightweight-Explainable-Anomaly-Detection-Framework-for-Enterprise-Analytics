"""
User Database Model
===================
Defines SQLAlchemy schema for user accounts.
"""

from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime
from backend.app.database.database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
