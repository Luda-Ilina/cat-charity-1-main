"""Базовый CRUD-класс для работы с ORM-моделями через AsyncSession."""

from fastapi.encoders import jsonable_encoder
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession


class CRUDBase:
    """Универсальные CRUD-операции для заданной модели SQLAlchemy."""

    def __init__(self, model):
        """Инициализирует CRUD-объект и сохраняет ссылку на модель."""
        self.model = model

    async def get(
        self,
        obj_id: int,
        session: AsyncSession,
    ):
        """Возвращает объект модели по идентификатору или None."""
        db_obj = await session.execute(
            select(self.model).where(
                self.model.id == obj_id,
            ),
        )
        return db_obj.scalars().first()

    async def get_multi(
        self,
        session: AsyncSession,
    ):
        """Возвращает список всех объектов модели."""
        db_objs = await session.execute(select(self.model))
        return db_objs.scalars().all()

    async def create(
        self,
        obj_in,
        session: AsyncSession,
    ):
        """Создаёт объект, коммитит транзакцию и обновляет его из БД."""
        obj_in_data = obj_in.model_dump()
        db_obj = self.model(**obj_in_data)
        session.add(db_obj)
        await session.commit()
        await session.refresh(db_obj)
        return db_obj

    async def create_no_commit(
        self,
        obj_in,
        session: AsyncSession,
    ):
        """Создаёт объект и добавляет в сессию без коммита транзакции."""
        obj_in_data = obj_in.model_dump()
        db_obj = self.model(**obj_in_data)
        session.add(db_obj)
        return db_obj

    async def update(
        self,
        db_obj,
        obj_in,
        session: AsyncSession,
    ):
        """Обновляет поля объекта, коммитит транзакцию и делает refresh."""
        obj_data = jsonable_encoder(db_obj)
        update_data = obj_in.dict(exclude_unset=True)

        for field in obj_data:
            if field in update_data:
                setattr(db_obj, field, update_data[field])
        session.add(db_obj)
        await session.commit()
        await session.refresh(db_obj)
        return db_obj

    async def remove(
        self,
        db_obj,
        session: AsyncSession,
    ):
        """Удаляет объект из БД и фиксирует изменения транзакцией."""
        await session.delete(db_obj)
        await session.commit()
        return db_obj
