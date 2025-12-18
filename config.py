import os

class Config:
    SECRET_KEY = os.environ.get('1234567890!"£$%^') or '1234567890!"£$%^'
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or 'sqlite:///app.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    JWT_SECRET_KEY = '1234567890!"£$%^'