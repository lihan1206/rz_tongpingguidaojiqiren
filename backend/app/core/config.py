from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(case_sensitive=False, extra="ignore")

    app_name: str = "瞳骋轨道机器人远程诊断与维护管理系统"
    app_secret: str = "tongping-rail-robot-secret"
    database_url: str = "postgresql+psycopg2://postgres:postgres@db:5432/tongping"
    token_hours: int = 12


settings = Settings()
