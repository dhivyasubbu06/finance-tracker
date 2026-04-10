"""Pydantic schemas for Transaction endpoints."""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field, field_validator

from app.models.transaction import TransactionType, Category


class TransactionCreate(BaseModel):
    amount: float = Field(..., gt=0, description="Must be a positive number")
    type: TransactionType
    category: Category
    description: Optional[str] = Field(None, max_length=500)
    date: Optional[datetime] = None

    @field_validator("amount")
    @classmethod
    def round_amount(cls, v: float) -> float:
        return round(v, 2)


class TransactionUpdate(BaseModel):
    amount: Optional[float] = Field(None, gt=0)
    type: Optional[TransactionType] = None
    category: Optional[Category] = None
    description: Optional[str] = Field(None, max_length=500)
    date: Optional[datetime] = None

    @field_validator("amount")
    @classmethod
    def round_amount(cls, v):
        if v is not None:
            return round(v, 2)
        return v


class TransactionResponse(BaseModel):
    id: str
    user_id: str
    amount: float
    type: TransactionType
    category: Category
    description: Optional[str]
    date: datetime
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}  #


class TransactionFilter(BaseModel):
    type: Optional[TransactionType] = None
    category: Optional[Category] = None
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    min_amount: Optional[float] = None
    max_amount: Optional[float] = None
