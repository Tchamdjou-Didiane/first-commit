# config.py
import os
from pathlib import Path

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'super-secret-key-123456'
    # Stocker la base dans `instance/` (chemin absolu, fiable sur Windows)
    _BASE_DIR = Path(__file__).resolve().parent
    _DB_PATH = (_BASE_DIR / "instance" / "pointage.db").as_posix()
    SQLALCHEMY_DATABASE_URI = f"sqlite:///{_DB_PATH}"
    SQLALCHEMY_TRACK_MODIFICATIONS = False