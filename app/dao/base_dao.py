"""Base DAO with async SQLAlchemy CRUD operations."""
from typing import ClassVar, Generic, TypeVar

from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.future import select
from sqlalchemy import update as sqlalchemy_update, delete as sqlalchemy_delete
from app.database import async_session_maker, Base


ModelType = TypeVar("ModelType", bound=Base)


class BaseDAO(Generic[ModelType]):
    """Base Data Access Object with common CRUD operations."""
    model: ClassVar[type[Base]]

    @classmethod
    async def find_all(cls, **filter_by):
        """Return all model instances matching the given filters.
        
        Args:
            **filter_by: Column equality filters passed to ``filter_by``.
            
        Returns:
            list[ModelType]: Matching model instances.
        """
        async with async_session_maker() as session:
            query = select(cls.model).filter_by(**filter_by)
            result = await session.execute(query)
            return result.scalars().all()

    @classmethod
    async def find_one_or_none_by_id(cls, data_id: int):
        """Return a model instance by primary key or None.
        
        Args:
            data_id: Primary key value.
            
        Returns:
            ModelType | None: Matching instance or None.
        """
        async with async_session_maker() as session:
            query = select(cls.model).filter_by(id=data_id)
            result = await session.execute(query)
            return result.scalar_one_or_none()

    @classmethod
    async def find_one_or_none_by_filter(cls, **filter_by):
        """Return the first model instance matching filters or None.
        
        Args:
            **filter_by: Column equality filters passed to ``filter_by``.
            
        Returns:
            ModelType | None: Matching instance or None.
        """
        async with async_session_maker() as session:
            query = select(cls.model).filter_by(**filter_by)
            result = await session.execute(query)
            return result.scalar_one_or_none()

    @classmethod
    async def add(cls, **values):
        """Create and persist a new model instance.
        
        Args:
            **values: Field values for the new instance.
            
        Returns:
            ModelType: Created and committed instance.
            
        Raises:
            SQLAlchemyError: If commit fails.
        """
        async with async_session_maker() as session:
            async with session.begin():
                new_instance = cls.model(**values)
                session.add(new_instance)
                try:
                    await session.commit()
                except SQLAlchemyError as e:
                    await session.rollback()
                    raise e
                return new_instance

    @classmethod
    async def update(cls, filter_by,  **values):
        """Update model rows matching the given filters.
        
        Args:
            filter_by: Column equality filters for the UPDATE WHERE clause.
            **values: Column values to set.
            
        Returns:
            int: Number of affected rows.
            
        Raises:
            SQLAlchemyError: If commit fails.
        """
        async with async_session_maker() as session:
            async with session.begin():
                query = (
                    sqlalchemy_update(cls.model)
                    .where(*[getattr(cls.model, k) == v for k, v in filter_by.items()])
                    .values(**values)
                    .execution_options(synchronize_session="fetch")
                )
                result = await session.execute(query)
                try:
                    await session.commit()
                except SQLAlchemyError as e:
                    await session.rollback()
                    raise e
                return result.rowcount

    @classmethod
    async def delete(cls, delete_all: bool = False, **filter_by):
        """Delete model rows matching the given filters.
        
        Args:
            delete_all: Allow deletion without filters (unused, kept for API).
            **filter_by: Column equality filters for the DELETE WHERE clause.
            
        Returns:
            int: Number of deleted rows.
            
        Raises:
            ValueError: If no filters provided and ``delete_all`` is False.
            SQLAlchemyError: If commit fails.
        """
        if not delete_all and not filter_by:
            raise ValueError("You need define at minimum one parameter for deleting")

        async with async_session_maker() as session:
            async with session.begin():
                query = sqlalchemy_delete(cls.model).filter_by(**filter_by)
                result = await session.execute(query)
                try:
                    await session.commit()
                except SQLAlchemyError as e:
                    await session.rollback()
                    raise e
                return result.rowcount
