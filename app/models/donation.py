"""ORM-модель SQLAlchemy для пожертвований пользователей."""
from typing import Optional

from sqlalchemy import Text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db import CommonCharityDonationFields


class Donation(CommonCharityDonationFields):
    """Пожертвование, средства которого распределяются по проектам."""

    comment: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    __table_args__ = CommonCharityDonationFields.common_constraints('donation')
