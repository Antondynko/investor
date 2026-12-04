from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    OPENAI_API_KEY: str = ""
    BROKER_API_URL: str = ""
    BROKER_API_TOKEN: str = ""


settings = Settings()
