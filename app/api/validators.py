"""Валидаторы и проверки бизнес-правил для целевых проектов."""

from datetime import datetime
from typing import Union

from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.constants import ZERO
from app.crud.charity_project import charity_project_crud
from app.models.charity_project import CharityProject


async def check_name_duplicate(
    project_name: str,
    session: AsyncSession,
) -> None:
    """Проверяет уникальность имени проекта и выбрасывает HTTPException."""
    project_id = await charity_project_crud.get_project_id_by_name(
        project_name, session,
    )
    if project_id is not None:
        raise HTTPException(
            status_code=400,
            detail='Проект с таким именем уже существует!',
        )


async def check_project_exists(
    project_id: int,
    session: AsyncSession,
) -> CharityProject:
    """Проверяет существование проекта и возвращает его объект из БД."""
    project = await charity_project_crud.get(project_id, session)
    if project is None:
        raise HTTPException(
            status_code=404,
            detail='Проект не найден!',
        )
    return project


async def check_if_project_is_invested(
    project_id: int,
    session: AsyncSession,
) -> CharityProject:
    """Запрещает удаление проекта, если в него уже инвестировали средства."""
    project = await check_project_exists(project_id, session)
    if project.invested_amount > ZERO:
        raise HTTPException(
            status_code=400,
            detail=(
                'Нельзя удалить проект,'
                'в который уже были инвестированы средства.'),
        )
    return project


async def check_if_project_is_closed(
    project_id: int,
    session: AsyncSession,
):
    """Запрещает редактирование закрытого проекта."""
    project = await check_project_exists(project_id, session)
    if project.fully_invested is True:
        raise HTTPException(
            status_code=400,
            detail='Закрытый проект нельзя редактировать',
        )
    return project


async def check_no_edit_full_amount(
    project_id: int,
    new_full_amount: Union[int, None],
    session: AsyncSession,
) -> CharityProject:
    """Проверяет допустимость нового full_amount относительно инвестиций."""
    project = await check_project_exists(project_id, session)

    if new_full_amount is None:
        return project

    if new_full_amount < project.invested_amount:
        raise HTTPException(
            status_code=422,
            detail='Нельзя установить требуемую сумму меньше уже вложенной.',
        )

    if new_full_amount == project.invested_amount:
        project.fully_invested = True
        project.close_date = datetime.now()

    return project
