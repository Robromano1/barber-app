from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    database_url: str = "sqlite+aiosqlite:///./scruff_barber.db"
    barber_name: str = "John"
    barbershop_name: str = "Scruff Barber"

    model_config = {"env_prefix": "SCRUFF_"}


settings = Settings()
