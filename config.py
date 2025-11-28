import os

class Config:
    SECRET_KEY = "hms-secret-key-123"
    SQLALCHEMY_DATABASE_URI = 'sqlite:///' + os.path.join(os.getcwd(), 'instance', 'hms.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False