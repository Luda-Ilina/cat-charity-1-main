"""ORM-модель SQLAlchemy для целевых проектов фонда."""
from sqlalchemy import CheckConstraint, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.constants import MAX_LENGTH
from app.core.db import CommonCharityDonationFields


class CharityProject(CommonCharityDonationFields):
    """Целевой проект, который получает инвестиции из пожертвований."""

    name: Mapped[str] = mapped_column(
        String(MAX_LENGTH),
        unique=True,
        nullable=False,
    )
    description: Mapped[str] = mapped_column(Text, nullable=False)

    __table_args__ = (
        *CommonCharityDonationFields.common_constraints('charityproject'),
        CheckConstraint(
            'LENGTH(name) >= 5',
            name='ck_project_name_len_ge_5',
        ),
        CheckConstraint(
            'LENGTH(description) >= 10',
            name='ck_project_desc_len_ge_10',
        ),
    )
