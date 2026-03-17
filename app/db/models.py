from typing import Annotated, Optional
import datetime
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import ForeignKey, String, Integer, Float, text
from .database import Base
import enum
from sqlalchemy.dialects.postgresql import ENUM as PG_ENUM

expired_created_at = Annotated[datetime.datetime, mapped_column(server_default=text("TIMEZONE('utc', now())"))]

class TitleStatus(enum.Enum):
    ongoing = "ongoing"
    finished = "finished"

class ViewingStatus(enum.Enum):
    planned = "planned"
    watching = "watching"
    finished = "finished"

class AnimeORM(Base):
    __tablename__ = "anime"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=False)
    title: Mapped[str]
    genre: Mapped[Optional[str]]
    rating: Mapped[Optional[str]]
    episodes: Mapped[Optional[int]]
    status: Mapped[Optional[TitleStatus]] = mapped_column(
    PG_ENUM(TitleStatus, name="status_type", create_type=True) # create_type=True допомагає Alembic
)

    user: Mapped[list["UserORM"]] = relationship(
        back_populates="anime",
        secondary="users_anime"
    )

class UserORM(Base):
    __tablename__ = "users" 

    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(String, nullable=False)
    email: Mapped[str] = mapped_column(String, nullable=False, unique=True)
    hashed_password: Mapped[str] = mapped_column(String, nullable=False)

    refresh_token: Mapped[list["RefreshTokenORM"]] = relationship(
        back_populates="user"
    )

    anime: Mapped[list["AnimeORM"]] = relationship(
        back_populates="user",
        secondary="users_anime"
    )

class UsersAnimeORM(Base):
    __tablename__ = "users_anime"

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        primary_key=True,
    )
    anime_id: Mapped[int] = mapped_column(
        ForeignKey("anime.id", ondelete="CASCADE"),
        primary_key=True,
    )
    viewing_status: Mapped[ViewingStatus] 
    latest_episode: Mapped[int]


class RefreshTokenORM(Base):
    __tablename__ = "refresh_tokens"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    created_at: Mapped[expired_created_at]
    expire_at: Mapped[expired_created_at]
    jti: Mapped[str]

    user: Mapped["UserORM"] = relationship(
        back_populates="refresh_token",
    )

