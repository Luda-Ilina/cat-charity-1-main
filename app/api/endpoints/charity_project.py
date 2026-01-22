"""Эндпоинты API для управления целевыми проектами фонда."""

from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.validators import (check_if_project_is_closed,
                                check_if_project_is_invested,
                                check_name_duplicate,
                                check_no_edit_full_amount)
from app.core.db import get_async_session
from app.crud.charity_project import charity_project_crud
from app.models.donation import Donation
from app.schemas.charity_project import (CharityProjectCreate,
                                         CharityProjectDB,
                                         CharityProjectUpdate)
from app.services.investment_logic import get_open, invest

router = APIRouter()

SessionDep = Annotated[AsyncSession, Depends(get_async_session)]


@router.post(
    '/',
    response_model=CharityProjectDB,
    response_model_exclude_none=True,
    description='Создать целевой проект.',
)
async def create_charity_project(
    project: CharityProjectCreate,
    session: SessionDep,
):
    """Создаёт проект и инвестирует в него свободные пожертвования."""
    await check_name_duplicate(project.name, session)
    # Замените вызов функции на вызов метода.
    new_project = await charity_project_crud.create_no_commit(project, session)
    await session.flush()
    open_donations = await get_open(Donation, session)
    await invest(new_project, open_donations)
    await session.commit()
    await session.refresh(new_project)
    return new_project


@router.get(
    '/',
    response_model=list[CharityProjectDB],
    response_model_exclude_none=True,
    description='Показать список всех целевых проектов.',
)
async def get_all_charity_projects(
    session: SessionDep,
):
    """Возвращает список всех целевых проектов фонда."""
    all_projects = await charity_project_crud.get_multi(session)
    return all_projects


@router.patch(
    '/{project_id}',
    response_model=CharityProjectDB,
    response_model_exclude_none=True,
    description=('''Редактировать целевой проект..<br>
                 <br>Закрытый проект нельзя редактировать;
                 нельзя установить требуемую сумму меньше уже вложенной.'''),
)
async def update_charity_project(
    project_id: int,
    obj_in: CharityProjectUpdate,
    session: SessionDep,
):
    """Обновляет проект, проверяя статус и допустимость суммы."""
    if obj_in.name is not None:
        await check_name_duplicate(obj_in.name, session)

    project = await check_if_project_is_closed(
        project_id, session,
    )
    project = await check_no_edit_full_amount(
        project_id,
        obj_in.full_amount,
        session,
    )
    project = await charity_project_crud.update(
        project, obj_in, session,
    )
    return project


@router.delete(
    '/{project_id}',
    response_model=CharityProjectDB,
    response_model_exclude_none=True,
    description=('''Удалить целевой проект.<br>
                 <br>Нельзя удалить проект, в который уже были
    инвестированы средства.'''),
)
async def delete_charity_project(
    project_id: int,
    session: SessionDep,
):
    """Удаляет проект, если в него ещё не инвестировали средства."""
    project = await check_if_project_is_invested(project_id, session)
    project = await charity_project_crud.remove(project, session)
    return project
