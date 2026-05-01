import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'campus-mall-secret-key')
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        'DATABASE_URL',
        'sqlite:///campus_mall.db'
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
