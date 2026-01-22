"""Pydantic-схемы для эндпоинтов работы с пожертвованиями."""
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field, PositiveInt, StrictBool

from app.core.constants import EXACT_TIME


class DonationBase(BaseModel):
    """Базовая схема пожертвования с общими полями."""

    full_amount: Optional[PositiveInt] = None
    comment: Optional[str] = None


class DonationCreate(DonationBase):
    """Схема для создания пожертвования."""

    full_amount: PositiveInt
    model_config = ConfigDict(extra='forbid')


class DonationDB(DonationCreate):
    """Схема ответа с базовой информацией о пожертвовании."""

    id: int
    create_date: datetime = Field(..., examples=[EXACT_TIME])
    model_config = ConfigDict(from_attributes=True, extra='forbid')


class DonationFullInfoDB(DonationDB):
    """Схема ответа пожертвования с полями инвестирования."""

    invested_amount: int
    fully_invested: StrictBool
    close_date: Optional[datetime] = Field(None, examples=[EXACT_TIME])
    model_config = ConfigDict(from_attributes=True, extra='forbid')
