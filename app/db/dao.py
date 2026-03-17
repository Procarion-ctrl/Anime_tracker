from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete, update
from app.db.schemas import UserCreateSchema
from app.db.models import AnimeORM, UserORM, RefreshTokenORM, UsersAnimeORM
from app.core.security import verify_password,  hash_password
from app.db.config import settings
from datetime import datetime, timezone, timedelta
import uuid, jwt

class BaseDAO:
    model = None

    @classmethod
    async def add(cls, session: AsyncSession, **data):
        new_obj = cls.model(**data)

        session.add(new_obj)
        await session.commit()
        await session.refresh(new_obj)
        return {"success": True}
    
    @classmethod
    async def delete(cls, session: AsyncSession, id):
        stmt = delete(cls.model).where(cls.model.id == id)

        await session.execute(stmt)
        await session.commit()
        return {"success": True}

    @classmethod
    async def find_all(cls, session: AsyncSession):
        stmt = select(cls.model)

        res = await session.execute(stmt)
        return res.scalars().all()
    
    
    @classmethod
    async def find(cls, session: AsyncSession, **filter_by):
        stmt = select(cls.model).filter_by(**filter_by) 

        res = await session.execute(stmt)
        return res.scalars().one_or_none()
    
    @classmethod
    async def update(cls, session: AsyncSession, id, **new_info):
        stmt = update(AnimeORM).where(AnimeORM.id == id).values(**new_info) 

        await session.execute(stmt)
        await session.commit()
        return {"success": True}
    
class AnimeDAO(BaseDAO):
    model = AnimeORM


class UserDAO(BaseDAO):
    model = UserORM
        
    @classmethod
    async def add(cls, *args, **kwargs):
        raise AttributeError()
    
    @classmethod
    async def register_user(cls, session: AsyncSession, user_data: UserCreateSchema):
        data = user_data.model_dump()

        data["hashed_password"] = hash_password(data.pop("password"))

        new_instance = cls.model(**data)
        session.add(new_instance)
        try:
            await session.commit()
        except Exception as e:
            await session.rollback()
            raise e
        return new_instance
    
class TokensDAO(BaseDAO):
    model = RefreshTokenORM

    @classmethod
    async def create_tokens(cls, session: AsyncSession, user_id:int):
        now = datetime.now(timezone.utc).replace(tzinfo=None)
        expire_refresh_datetime = now + timedelta(days=settings.RT_EXPIRY_DAYS)
        expire_refresh_unix = int(expire_refresh_datetime.timestamp())
        
        expire_access_datetime = now + timedelta(minutes=settings.AT_EXPIRY_MINUTES)
        expire_access_unix = int(expire_access_datetime.timestamp())

        session_id = str(uuid.uuid4())

        refresh_payload = {
            "sub": str(user_id),
            "jti": session_id,
            "exp": expire_refresh_unix,
            "token_type": "refresh",
        }

        await cls.add(
            session=session,
            user_id=user_id,
            created_at=now,
            expire_at=expire_refresh_datetime,
            jti=session_id,
        )

        access_payload = {
            "sub": str(user_id),
            "exp": expire_access_unix,
            "token_type": "access",
        }

        access_token = jwt.encode(access_payload, settings.SECRET_KEY, settings.ALGORITHM)
        refresh_token = jwt.encode(refresh_payload, settings.SECRET_KEY, settings.ALGORITHM)

        return access_token, refresh_token
    
class UserAnimeDAO(BaseDAO):
    model = UsersAnimeORM
    