import logging
import os
from logging.handlers import RotatingFileHandler

def setup_logging():
    """Configure logging for the application."""
    log_level = os.getenv("LOG_LEVEL", "INFO")
    
    # Create logs directory if it doesn't exist
    os.makedirs("logs", exist_ok=True)
    
    # Configure root logger
    logging.basicConfig(
        level=getattr(logging, log_level),
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        handlers=[
            # Console handler
            logging.StreamHandler(),
            # File handler with rotation
            RotatingFileHandler(
                "logs/chatbot.log",
                maxBytes=10485760,  # 10MB
                backupCount=5
            )
        ]
    )
    
    return logging.getLogger(__name__)
