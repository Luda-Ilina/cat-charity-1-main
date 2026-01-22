"""Pydantic-схемы для эндпоинтов работы с целевыми проектами."""
from datetime import datetime
from typing import Optional

from pydantic import (BaseModel, ConfigDict, Field, PositiveInt, StrictBool,
                      StrictStr)

from app.core.constants import (EXACT_TIME, MAX_LENGTH, MIN_LENGTH,
                                MIN_LENGTH_DESCRIPTION)


class CharityProjectBase(BaseModel):
    """Базовая схема проекта с общими полями."""

    name: Optional[str] = Field(
        None,
        min_length=MIN_LENGTH,
        max_length=MAX_LENGTH,
    )
    description: Optional[str] = Field(
        None,
        min_length=MIN_LENGTH_DESCRIPTION,
    )
    full_amount: Optional[PositiveInt] = None


class CharityProjectCreate(CharityProjectBase):
    """Схема для создания целевого проекта."""

    name: StrictStr = Field(..., min_length=MIN_LENGTH, max_length=MAX_LENGTH)
    description: StrictStr = Field(..., min_length=MIN_LENGTH_DESCRIPTION)
    full_amount: PositiveInt
    model_config = ConfigDict(extra='forbid')


class CharityProjectUpdate(CharityProjectBase):
    """Схема для частичного обновления целевого проекта."""

    model_config = ConfigDict(extra='forbid')


class CharityProjectDB(CharityProjectCreate):
    """Схема ответа проекта с полями инвестирования."""

    id: int
    invested_amount: int
    fully_invested: StrictBool
    create_date: datetime = Field(..., examples=[EXACT_TIME])
    close_date: Optional[datetime] = Field(None, examples=[EXACT_TIME])
    model_config = ConfigDict(from_attributes=True, extra='forbid')
