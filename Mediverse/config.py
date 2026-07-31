import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

class Config:
    SECRET_KEY = 'mediverse-secret-key-2024-change-in-production'
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        'SQLALCHEMY_DATABASE_URI',
        os.environ.get('DATABASE_URL', 'sqlite:///mediverse.db')
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # MySQL configuration example:
    # export SQLALCHEMY_DATABASE_URI='mysql+pymysql://username:password@localhost/mediverse'
    # or on Windows PowerShell:
    # $env:SQLALCHEMY_DATABASE_URI='mysql+pymysql://username:password@localhost/mediverse'
    
    # Google OAuth
    GOOGLE_CLIENT_ID = os.environ.get('GOOGLE_CLIENT_ID', '')
    GOOGLE_CLIENT_SECRET = os.environ.get('GOOGLE_CLIENT_SECRET', '')
    GOOGLE_DISCOVERY_URL = 'https://accounts.google.com/.well-known/openid-configuration'
    
    # Upload settings
    UPLOAD_FOLDER = os.path.join(BASE_DIR, 'static', 'uploads')
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max upload

