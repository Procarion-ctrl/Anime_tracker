from pydantic import Field, BaseModel, EmailStr
from app.db.models import ViewingStatus

class AnimeCreateSchema(BaseModel):
    id: int
    title: str
    genre: str | None = None
    rating: str | None = None
    episodes: int
    status: str

class AnimeReadSchema(AnimeCreateSchema):    
    class Config:
        from_attributes = True


class UserCreateSchema(BaseModel):
    username: str
    email: EmailStr
    password: str = Field(..., max_length=72)

class UserReadSchema(UserCreateSchema):
    id: int

    class Config:
        from_attributes = True

class UserLoginSchema(BaseModel):
    login_data: str = Field(..., min_length=3, description="Email або Username")
    password: str = Field(..., min_length=5)

class UserAnimeCreateSchema(BaseModel):
    anime_id: int = Field(..., gt=0, description="ID аніме з бази") 
    latest_episode: int = Field(0, ge=0, description="Остання переглянута серія")
    viewing_status: ViewingStatus = Field(default=ViewingStatus.planned)