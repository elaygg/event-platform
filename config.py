import os

from dotenv import load_dotenv

load_dotenv()

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

SECRET_KEY = os.environ.get("SECRET_KEY")
if not SECRET_KEY:
    raise RuntimeError(
        "SECRET_KEY is not set. Copy .env.example to .env and fill it in."
    )

DATABASE_PATH = os.environ.get("DATABASE_PATH", os.path.join(BASE_DIR, "events.db"))
DEBUG = os.environ.get("FLASK_DEBUG", "0") == "1"
