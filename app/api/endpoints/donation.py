"""Эндпоинты API для создания и просмотра пожертвований."""

from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import get_async_session
from app.crud.donation import donation_crud
from app.models.charity_project import CharityProject
from app.schemas.donation import DonationCreate, DonationDB, DonationFullInfoDB
from app.services.investment_logic import get_open, invest

router = APIRouter()

SessionDep = Annotated[AsyncSession, Depends(get_async_session)]


@router.get(
    '/',
    response_model=list[DonationFullInfoDB],
    response_model_exclude_none=True,
    description='Показать список всех пожертвований.',
)
async def get_all_donations(
    session: SessionDep,
):
    """Возвращает список всех пожертвований фонда."""
    all_donations = await donation_crud.get_multi(session)
    return all_donations


@router.post(
    '/',
    response_model=DonationDB,
    response_model_exclude_none=True,
    description='Создать пожертвование.',
)
async def create_donation(
    donation: DonationCreate,
    session: SessionDep,
):
    """Создаёт пожертвование и распределяет его по открытым проектам."""
    new_donate = await donation_crud.create_no_commit(donation, session)
    await session.flush()
    open_projects = await get_open(CharityProject, session)
    await invest(new_donate, open_projects)
    await session.commit()
    await session.refresh(new_donate)
    return new_donate
