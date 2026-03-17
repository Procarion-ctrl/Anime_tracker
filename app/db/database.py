from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from sqlalchemy.orm import Session, sessionmaker, DeclarativeBase
from sqlalchemy import URL, NullPool, create_engine, text
from .config import settings
from typing import Annotated
from fastapi import Depends
import sys

IS_SCRIPT = any(arg in sys.argv[0] for arg in ["manage.py", "pytest"])

def get_engine_params():
    params = {
        "url": settings.DATABASE_URL_asyncpg,
        "echo": True, # Можна вимкнути на релізі
    }
    
    if IS_SCRIPT:
        # Режим для налаштування БД та Тестів
        params["poolclass"] = NullPool
    else:
        # Режим для Роботи (FastAPI)
        params["pool_size"] = 5
        params["max_overflow"] = 10
        # QueuePool використовується автоматично, якщо не вказано інше
        
    return params

# Створюємо один двигун, який сам знає, як йому працювати
engine = create_async_engine(**get_engine_params())

session_factory = async_sessionmaker(engine, expire_on_commit=False)

async def get_session():
    async with session_factory() as session:
        yield session

SessionDep = Annotated[AsyncSession, Depends(get_session)]

class Base(DeclarativeBase):
    pass

    repr_cols_num = 3
    repr_cols = tuple()
    
    def __repr__(self):
        """Relationships не используются в repr(), т.к. могут вести к неожиданным подгрузкам"""
        cols = []
        for idx, col in enumerate(self.__table__.columns.keys()):
            if col in self.repr_cols or idx < self.repr_cols_num:
                cols.append(f"{col}={getattr(self, col)}")

        return f"<{self.__class__.__name__} {', '.join(cols)}>"
