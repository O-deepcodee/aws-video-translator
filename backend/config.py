import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    SECRET_KEY = os.getenv('SECRET_KEY', 'change-me')
    SQLALCHEMY_DATABASE_URI = os.getenv('DATABASE_URL')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    JWT_SECRET_KEY = os.getenv('JWT_SECRET_KEY', 'change-me-jwt')
    CORS_ORIGINS = os.getenv('CORS_ORIGINS', '*')
    S3_INPUT_BUCKET = os.getenv('S3_INPUT_BUCKET')
    S3_OUTPUT_BUCKET = os.getenv('S3_OUTPUT_BUCKET')
    AWS_REGION = os.getenv('AWS_REGION', 'us-east-1')
    STATE_MACHINE_ARN = os.getenv('STATE_MACHINE_ARN')
    RATE_LIMIT_DEFAULT = os.getenv('RATE_LIMIT_DEFAULT', '100 per hour')
