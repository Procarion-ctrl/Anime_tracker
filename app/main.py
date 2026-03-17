import os
import sys
sys.path.insert(1, os.path.join(sys.path[0], ".."))

from fastapi import FastAPI
import uvicorn
import api.anime as anime 
import api.auth as auth 
import app.db.database as db

app = FastAPI()
app.include_router(anime.router)
app.include_router(auth.router)


if __name__ == "__main__":
    uvicorn.run("main:app", reload = True)