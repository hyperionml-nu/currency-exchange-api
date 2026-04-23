from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    redis_url: str
    rapidapi_proxy_secret: str
    owner_api_key: str | None = None
    environment: str = "development"

    class Config:
        env_file = ".env"


settings = Settings()
