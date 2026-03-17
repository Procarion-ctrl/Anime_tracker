from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    DB_HOST: str
    DB_PORT: int
    DB_USER: str
    DB_PASS: str

    DB_TEST: str
    DB_DEV: str

    SECRET_KEY: str
    ALGORITHM: str = "HS256"

    AT_EXPIRY_MINUTES: int = 10
    RT_EXPIRY_DAYS: int = 7

    @property
    def DATABASE_URL_asyncpg(self):
        return f"postgresql+asyncpg://{self.DB_USER}:{self.DB_PASS}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_DEV}"

    @property
    def DATABASE_URL_psycopg(self):
        return f"postgresql+psycopg://{self.DB_USER}:{self.DB_PASS}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_DEV}"
    

    @property
    def DATABASE_URL_COURSE_asyncpg(self):
        return f"postgresql+asyncpg://{self.DB_USER}:{self.DB_PASS}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_TEST}"

    @property
    def DATABASE_URL_COURSE_psycopg(self):
        return f"postgresql+psycopg://{self.DB_USER}:{self.DB_PASS}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_TEST}"
    
    model_config = SettingsConfigDict(env_file=".env")#

settings = Settings()