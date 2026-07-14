from functools import lru_cache
from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parent.parent

class Settings(BaseSettings):
    app_name: str = "LungAI CT Classification System"
    app_env: str = "development"
    debug: bool = True
    secret_key: str = "change-this-secret-key"
    database_host: str = "127.0.0.1"
    database_port: int = 3306
    database_name: str = "lung_ai_db"
    database_user: str = "root"
    database_password: str = ""
    session_expire_minutes: int = 120
    max_upload_size_mb: int = 10
    model_directory: str = str(BASE_DIR / "ml_models")
    default_model_code: str = "IV3MNV2"
    allowed_image_extensions: str = "jpg,jpeg,png,bmp"
    model_config = SettingsConfigDict(env_file=BASE_DIR / ".env", case_sensitive=False, extra="ignore")

    @property
    def database_url(self) -> str:
        from urllib.parse import quote_plus
        return f"mysql+pymysql://{self.database_user}:{quote_plus(self.database_password)}@{self.database_host}:{self.database_port}/{self.database_name}?charset=utf8mb4"

    @property
    def allowed_extensions(self) -> list[str]:
        return [x.strip().lower() for x in self.allowed_image_extensions.split(",") if x.strip()]

@lru_cache
def get_settings() -> Settings:
    return Settings()

settings = get_settings()
