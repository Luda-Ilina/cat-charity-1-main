"""Настройки БД, базовые модели и зависимость для AsyncSession."""
from datetime import datetime
from typing import Optional

from sqlalchemy import Boolean, CheckConstraint, DateTime, Integer, func, text
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
from sqlalchemy.orm import (DeclarativeBase, Mapped, declared_attr,
                            mapped_column)

from app.core.config import settings
from app.core.constants import ZERO


class Base(DeclarativeBase):
    """Декларативная база для всех ORM-моделей."""

    pass


class CommonMixin:
    """Общие поля и соглашения для ORM-моделей проекта."""

    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower()
    id: Mapped[int] = mapped_column(Integer, primary_key=True)


class CommonCharityDonationFields(CommonMixin, Base):
    """Общие поля для моделей CharityProject и Donation."""

    __abstract__ = True
    full_amount: Mapped[int] = mapped_column(
        Integer, nullable=False,
    )
    invested_amount: Mapped[int] = mapped_column(
        Integer, default=ZERO, server_default=text('0'), nullable=False,
    )
    fully_invested: Mapped[bool] = mapped_column(
        Boolean, default=False, server_default=text('0'), nullable=False,
    )
    create_date: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.now,
        server_default=func.now(),
        nullable=False,
    )
    close_date: Mapped[Optional[datetime]] = mapped_column(
        DateTime,
        nullable=True,
    )

    @staticmethod
    def common_constraints(table_name: str):
        """Возвращает общие check-constraints для указанной таблицы."""
        return (
            CheckConstraint(
                'full_amount > 0',
                name=f'ck_{table_name}_full_amount_gt_0'),
            CheckConstraint(
                'invested_amount >= 0',
                name=f'ck_{table_name}_invested_amount_ge_0'),
            CheckConstraint(
                'invested_amount <= full_amount',
                name=f'ck_{table_name}_invested_le_full_amount'),
        )


engine = create_async_engine(settings.database_url)

AsyncSessionLocal = async_sessionmaker(engine, expire_on_commit=False)


async def get_async_session():
    """Возвращает асинхронную сессию SQLAlchemy для запроса."""
    async with AsyncSessionLocal() as async_session:
        yield async_session
