from typing import Annotated

from fastapi import Depends, HTTPException, APIRouter, Response, Request
from fastapi.security import OAuth2PasswordRequestForm
from app.db.schemas import UserCreateSchema, UserReadSchema, UserLoginSchema
from app.db.dao import UserDAO, TokensDAO
from app.db.database import SessionDep
from app.core.security import verify_password
from jose import jwt, JWTError
from app.db.config import settings

router = APIRouter(
    prefix="/auth",
)

@router.post("/register")
async def register_user(data: UserCreateSchema, session: SessionDep):
    user_exists = await UserDAO.find(session, email=data.email)
    if user_exists:
        raise HTTPException(status_code=400, detail="User already registered")

    return await UserDAO.register_user(session, data)

@router.post("/login")
async def login_user(user_data: Annotated[OAuth2PasswordRequestForm, Depends()], session: SessionDep, response: Response):
    user = await UserDAO.find(session, username=user_data.username)
    if not user or not verify_password(user_data.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Wrong email/username or password.")

    access_token, refresh_token = await TokensDAO.create_tokens(session=session, user_id=user.id)

    response.set_cookie(key="refresh_token", value=refresh_token, httponly=True)
    return {"access_token": access_token, "token_type": "bearer"}

@router.post("/refresh")
async def refresh_tokens(request: Request, response: Response, session: SessionDep):
    old_refresh_token = request.cookies.get("refresh_token")
    if not old_refresh_token:
        raise HTTPException(status_code=401, detail="Refresh token missing")
    
    payload = jwt.decode(old_refresh_token, settings.SECRET_KEY, settings.ALGORITHM)
    if not payload or payload.get("token_type") != "refresh":
        raise HTTPException(status_code=401, detail="Invalid refresh token")
    
    jti = payload.get("jti")
    user_id = int(payload.get("sub"))

    db_token = await TokensDAO.find(session, id=jti)
    if not db_token:
        raise HTTPException(status_code=401, detail="Session expired or revoked")
    
    await TokensDAO.delete(session, id=jti)

    new_access_token, new_refresh_token = await TokensDAO.create_tokens(session, user_id)

    response.set_cookie(key="refresh_token", value=new_refresh_token, httponly=True)

    return {"access_token": new_access_token, "token_type": "bearer"}
     
           
