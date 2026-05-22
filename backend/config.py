import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')
    SQLALCHEMY_DATABASE_URI = (
        f"mysql+pymysql://{os.environ.get('DATABASE_USER', 'root')}:"
        f"{os.environ.get('DATABASE_PASSWORD', '')}@"
        f"{os.environ.get('DATABASE_HOST', 'localhost')}:"
        f"{os.environ.get('DATABASE_PORT', '3306')}/"
        f"{os.environ.get('DATABASE_NAME', 'finance_db')}"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'
    PERMANENT_SESSION_LIFETIME = 86400
