from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import jwt, JWTError
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.database import SessionDep
from app.db.config import settings
from app.db.dao import UserDAO
from app.db.models import UserORM
from typing import Annotated


oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


async def get_curent_user(
        session: SessionDep,
        token: str = Depends(oauth2_scheme),
) -> UserORM:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        user_id = payload.get("sub")
        print(f"--- DEBUG ---")
        print(f"Token Sub (user_id): {user_id} (Type: {type(user_id)})")
        
        if user_id is None:
            raise credentials_exception
    except JWTError as e:
        print(f"JWT Decode Error: {e}")
        raise credentials_exception
    
    user = await UserDAO.find(session, id=int(user_id))
    if user is None:
        raise credentials_exception


    return user

UserAutorizationDep = Annotated[UserORM, Depends(get_curent_user)]
