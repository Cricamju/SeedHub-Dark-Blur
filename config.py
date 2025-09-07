import os

class Config:
    SECRET_KEY = os.urandom(24)
    SQLALCHEMY_DATABASE_URI = "postgresql://postgres:0426@localhost/seed"
    SQLALCHEMY_TRACK_MODIFICATIONS = False