"""Логика инвестирования пожертвований в целевые проекты фонда."""

from datetime import datetime
from typing import List, Type, Union

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.constants import ZERO
from app.models.charity_project import CharityProject
from app.models.donation import Donation


def close_if_fully_invested(
        obj: Union[CharityProject, Donation],
        now: datetime,
) -> None:
    """Закрывает объект, если он полностью профинансирован."""
    if obj.invested_amount == obj.full_amount:
        obj.fully_invested = True
        obj.close_date = now


def how_many_left(obj: Union[CharityProject, Donation]) -> int:
    """Возвращает остаток средств: full_amount минус invested_amount."""
    return obj.full_amount - obj.invested_amount


async def get_open(
        model: Type[Union[CharityProject, Donation]],
        session: AsyncSession,
) -> list[Union[CharityProject, Donation]]:
    """Возвращает открытые объекты модели, отсортированные по дате."""
    statement = select(model).where(
        model.fully_invested.is_(False)).where(
            model.invested_amount < model.full_amount).order_by(
                model.create_date,
    )
    result = await session.execute(statement)
    return result.scalars().all()


async def invest(
    target: Union[Donation, CharityProject],
    sources: List[Union[Donation, CharityProject]],
) -> None:
    """Распределяет средства target по источникам sources до исчерпания."""
    now = datetime.now()
    while how_many_left(target) > ZERO and sources:
        source = sources[ZERO]
        source_left = how_many_left(source)
        target_left = how_many_left(target)
        to_invest = min(target_left, source_left)
        source.invested_amount += to_invest
        target.invested_amount += to_invest
        if how_many_left(source) == ZERO:
            close_if_fully_invested(source, now)
            sources.pop(ZERO)
        if how_many_left(target) == ZERO:
            close_if_fully_invested(target, now)
            break
