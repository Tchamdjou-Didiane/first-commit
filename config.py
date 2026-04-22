# config.py
import os
from pathlib import Path

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'super-secret-key-123456'
    
    # Configuration de la base de données
    DATABASE_URL = os.environ.get('DATABASE_URL')
    if DATABASE_URL:
        SQLALCHEMY_DATABASE_URI = DATABASE_URL
    else:
        # Fallback pour le développement local
        _BASE_DIR = Path(__file__).resolve().parent
        _DB_PATH = (_BASE_DIR / "instance" / "pointage.db").as_posix()
        SQLALCHEMY_DATABASE_URI = f"sqlite:///{_DB_PATH}"
    
    SQLALCHEMY_TRACK_MODIFICATIONS = False