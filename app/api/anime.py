from fastapi import APIRouter, HTTPException, status
from app.db.database import SessionDep
from app.api.dependencies import UserAutorizationDep
from app.db.schemas import AnimeCreateSchema, UserAnimeCreateSchema
from app.db.dao import AnimeDAO, UserAnimeDAO
from sqlalchemy import select

router = APIRouter(
    prefix="/anime",
)

#JIKAN_URL = "https://api.jikan.moe/v4"

@router.post("/add_anime")
async def add_anime(data: AnimeCreateSchema, session: SessionDep):
    anime_exists = await AnimeDAO.find(session, title=data.title)
    if anime_exists:
        raise HTTPException(status_code=400, detail="Anime already in system")
    
    return await AnimeDAO.add(session, **data.model_dump())    

@router.get("/get_anime")
async def get_anime(session: SessionDep):
    result = await AnimeDAO.find_all(session)
    return result

@router.get("/search")
async def search_anime(
    session: SessionDep,
    title: str,
):
    result = await AnimeDAO.find(
        session,
        title=title,
    )

    return result

@router.post("/add_anime_in_user_portifolio")
async def add_anime_in_user_portifolio(data: UserAnimeCreateSchema,session: SessionDep, user: UserAutorizationDep) -> dict:
    anime = await AnimeDAO.find(session, id=data.anime_id)
    if not anime:
        raise HTTPException(
            status_code=404,
            detail="The anime was not found in the database. Please add it to the catalog first."
        )
    
    if data.viewing_status == "planned" and data.latest_episode != 0:
        raise HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail="Incorrect data: in the 'Planned' status, the number of series should be 0."
        )
    
    if data.viewing_status == "watching" and data.latest_episode > 0 and data.latest_episode < anime.episodes:
        raise HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail=f"Incorrect data: in the 'Watching' status, the number of series should be between 1 and {anime.episodes - 1}."
        )
    
    if data.viewing_status == "finished" and data.latest_episode != anime.episodes:
        raise HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail=f"Incorrect data: in the 'Finished' status, the number of series should be {anime.episodes - 1}."
        )

    await UserAnimeDAO.add(session, user_id = user.id, **data.model_dump())

    return {
        "status": "success", 
        "message": f"Аніме '{anime.title}' додано до вашого списку"
    }
