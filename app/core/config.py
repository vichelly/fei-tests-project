from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    """Carrega as configurações do ambiente a partir do .env."""
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding='utf-8')

    DATABASE_URL: str
    DB_USER: str
    DB_PASSWORD: str
    LOG_LEVEL: str = "INFO"

# Instância única que será usada em todo o projeto
settings = Settings()
