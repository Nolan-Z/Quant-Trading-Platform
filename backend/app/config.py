from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    APP_NAME: str = "Quant Trading Platform"
    DEBUG: bool = False
    API_V1_PREFIX: str = "/api/v1"
    CORS_ORIGINS: list[str] = ["http://localhost:5173"]

    PG_HOST: str = "localhost"
    PG_PORT: int = 5432
    PG_USER: str = "quant"
    PG_PASSWORD: str = "quant123"
    PG_DATABASE: str = "quant_trading"

    @property
    def PG_URL(self) -> str:
        return f"postgresql+asyncpg://{self.PG_USER}:{self.PG_PASSWORD}@{self.PG_HOST}:{self.PG_PORT}/{self.PG_DATABASE}"

    @property
    def PG_URL_SYNC(self) -> str:
        return f"postgresql://{self.PG_USER}:{self.PG_PASSWORD}@{self.PG_HOST}:{self.PG_PORT}/{self.PG_DATABASE}"

    QUESTDB_HOST: str = "localhost"
    QUESTDB_HTTP_PORT: int = 9000
    QUESTDB_ILP_PORT: int = 9009

    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 6379
    REDIS_DB: int = 0

    @property
    def REDIS_URL(self) -> str:
        return f"redis://{self.REDIS_HOST}:{self.REDIS_PORT}/{self.REDIS_DB}"

    SECRET_KEY: str = "change-me-in-production"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24

    ANTHROPIC_API_KEY: str = ""

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}


settings = Settings()
