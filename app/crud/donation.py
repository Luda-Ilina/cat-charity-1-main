"""CRUD-операции для модели Donation."""

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.crud.base import CRUDBase
from app.models.donation import Donation


class CRUDDonation(CRUDBase):
    """CRUD-слой для пожертвований с дополнительными выборками."""

    async def get_donation_with_comment(
            self,
            *,
            session: AsyncSession,
    ) -> list[Donation]:
        """Возвращает пожертвования с непустым комментарием пользователя."""
        statement = select(Donation).where(
            Donation.comment.is_not(None)).where(
                func.trim(Donation.comment) != '',
        )
        donations = await session.execute(statement)
        return donations.scalars().all()


donation_crud = CRUDDonation(Donation)
