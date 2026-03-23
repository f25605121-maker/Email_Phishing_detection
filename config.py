"""
Configuration settings for the Phishing Detection System
"""
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class Config:
    """Base configuration"""
    
    # Model Configuration
    MODEL_PATH = os.getenv("MODEL_PATH", "phishing_model.pkl")
    VECTORIZER_PATH = os.getenv("VECTORIZER_PATH", "tfidf_vectorizer.pkl")
    TFIDF_MAX_FEATURES = int(os.getenv("TFIDF_MAX_FEATURES", 3000))
    
    # Gmail Configuration
    GMAIL_CREDENTIALS_PATH = os.getenv("GMAIL_CREDENTIALS_PATH", "credentials.json")
    GMAIL_TOKEN_PATH = os.getenv("GMAIL_TOKEN_PATH", "token.json")
    
    # IMAP Configuration
    IMAP_SERVER = os.getenv("IMAP_SERVER", "imap.gmail.com")
    IMAP_PORT = int(os.getenv("IMAP_PORT", 993))
    
    # Logging Configuration
    LOG_FILE_PATH = os.getenv("LOG_FILE_PATH", "logs/alerts.log")
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
    
    # Flask Configuration
    FLASK_ENV = os.getenv("FLASK_ENV", "development")
    FLASK_DEBUG = os.getenv("FLASK_DEBUG", "True").lower() == "true"
    FLASK_HOST = os.getenv("FLASK_HOST", "127.0.0.1")
    FLASK_PORT = int(os.getenv("FLASK_PORT", 5001))
    
    # Detection Configuration
    CONFIDENCE_THRESHOLD = float(os.getenv("CONFIDENCE_THRESHOLD", 0.5))
    
    # Text preprocessing
    STOPWORDS_LANGUAGE = "english"
    MIN_EMAIL_LENGTH = 20


class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True


class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False
    FLASK_ENV = "production"


class TestingConfig(Config):
    """Testing configuration"""
    TESTING = True
    LOG_FILE_PATH = "logs/test_alerts.log"


# Select configuration based on environment
config = DevelopmentConfig if os.getenv("FLASK_ENV", "development") == "development" else ProductionConfig
