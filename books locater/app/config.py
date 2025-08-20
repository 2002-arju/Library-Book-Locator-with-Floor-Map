import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-change-me")

    # Database: use DATABASE_URL if set, otherwise SQLite in instance folder
    _default_sqlite_path = os.path.join(os.getcwd(), "instance", "app.db")
    SQLALCHEMY_DATABASE_URI = os.getenv(
        "DATABASE_URL",
        f"sqlite:///{_default_sqlite_path}"
    )
    # If using MySQL, example:
    # mysql+pymysql://username:password@host:3306/dbname

    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # App specifics
    ITEMS_PER_PAGE = int(os.getenv("ITEMS_PER_PAGE", "20"))
