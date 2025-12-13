import os

class Settings:
    def __init__(self):
        # Получаем настройки из переменных окружения или используем значения по умолчанию
        self.mysql_host = os.getenv("MYSQL_HOST", "mysql")
        self.mysql_port = os.getenv("MYSQL_PORT", "3306")
        self.mysql_user = os.getenv("MYSQL_USER", "task_user")
        self.mysql_password = os.getenv("MYSQL_PASSWORD", "task_password")
        self.mysql_database = os.getenv("MYSQL_DATABASE", "task_db")
        self.enable_tracing = os.getenv("ENABLE_TRACING", "false").lower() == "true"
    
    @property
    def database_url(self):
        return f"mysql+pymysql://{self.mysql_user}:{self.mysql_password}@{self.mysql_host}:{self.mysql_port}/{self.mysql_database}"

settings = Settings()