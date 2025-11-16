from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    database_url: str = "sqlite:///./tasks.db"
    amqp_url: str = "amqp://guest:guest@rabbitmq:5672/"
    report_storage_path: str = "./reports"
    
    class Config:
        env_file = ".env"

settings = Settings()
