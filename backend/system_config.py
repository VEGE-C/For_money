from pydantic_settings import BaseSettings
from functools import lru_cache

class Settings(BaseSettings):
    APP_NAME: str = "Fund Valuation System"
    API_V1_STR: str = "/api/v1"
    DEBUG: bool = True
    
    # Cache settings (in seconds)
    CACHE_TTL_REALTIME: int = 60  # 1 minute for real-time data
    CACHE_TTL_INDEX: int = 300    # 5 minutes for index data
    CACHE_TTL_FUND_INFO: int = 86400 # 24 hours for static fund info

    class Config:
        env_file = ".env"

@lru_cache()
def get_settings():
    return Settings()
