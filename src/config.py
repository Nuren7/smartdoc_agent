from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    APP_NAME: str = "smartdoc_agent"
    DATABASE_URL: str = "sqlite:///./smartdoc_agent.db"
    GROQ_API_KEY:str = ""
    GROQ_MODEL: str = "llama-3.3-70b-versatile"
    MAX_PROMPT_LENGHT: int = 500
    
    model_config = SettingsConfigDict(
      env_file= ".env",
      env_file_encoding="utf-8",
      extra="ignore"
    )
    
settings = Settings()
