import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    bot_token = os.getenv("BOT_TOKEN")
    db_user = os.getenv("DB_USER")
    db_pass = os.getenv("DB_PASS")
    db_name = os.getenv("DB_NAME")
    db_host = os.getenv("DB_HOST")
    db_port = os.getenv("DB_PORT", "5432")

    admins = list(map(int, os.getenv("ADMINS", "").split(",")))  # <-- Bu muhim!

    @property
    def db_url(self):
        return f"postgresql://{self.db_user}:{self.db_pass}@{self.db_host}:{self.db_port}/{self.db_name}"

def load_config():
    return Config()
