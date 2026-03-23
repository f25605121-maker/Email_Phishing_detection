"""
Structured logging module for the Phishing Detection System
Provides JSON-formatted logs for better forensic analysis
"""
import json
import logging
import os
from datetime import datetime
from config import Config


class JSONFormatter(logging.Formatter):
    """Custom JSON formatter for structured logging"""
    
    def format(self, record):
        log_obj = {
            "timestamp": datetime.utcnow().isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }
        
        # Add extra fields if present
        if hasattr(record, "email_preview"):
            log_obj["email_preview"] = record.email_preview
        if hasattr(record, "detection_result"):
            log_obj["detection_result"] = record.detection_result
        if hasattr(record, "confidence"):
            log_obj["confidence"] = record.confidence
        if hasattr(record, "alert_level"):
            log_obj["alert_level"] = record.alert_level
        if hasattr(record, "source"):
            log_obj["source"] = record.source
            
        return json.dumps(log_obj)


def setup_logger(name="phishing_detection", log_file=None):
    """
    Setup structured logger with JSON formatting
    
    Args:
        name (str): Logger name
        log_file (str): Path to log file (if None, uses config default)
        
    Returns:
        logging.Logger: Configured logger instance
    """
    if log_file is None:
        log_file = Config.LOG_FILE_PATH
    
    # Create logs directory if it doesn't exist
    log_dir = os.path.dirname(log_file)
    if log_dir and not os.path.exists(log_dir):
        os.makedirs(log_dir, exist_ok=True)
    
    logger = logging.getLogger(name)
    logger.setLevel(getattr(logging, Config.LOG_LEVEL))
    
    # Clear existing handlers
    logger.handlers.clear()
    
    # File handler with JSON formatting
    file_handler = logging.FileHandler(log_file, encoding='utf-8')
    file_handler.setFormatter(JSONFormatter())
    
    # Console handler with simple formatting
    console_handler = logging.StreamHandler()
    console_formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    console_handler.setFormatter(console_formatter)
    
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)
    
    return logger


def log_detection(logger, email_preview, result, confidence, source="web_api", alert_level=None):
    """
    Log a detection event with structured data
    
    Args:
        logger: Logger instance
        email_preview (str): First 100 characters of email
        result (str): "PHISHING" or "LEGITIMATE"
        confidence (float): Confidence percentage
        source (str): Source of detection (web_api, gmail, imap, cli)
        alert_level (str): Alert level (HIGH, MEDIUM, LOW)
    """
    if alert_level is None:
        alert_level = "HIGH" if result == "PHISHING" else "LOW"
    
    # Create a log record with extra fields
    extra = {
        "email_preview": email_preview,
        "detection_result": result,
        "confidence": round(confidence, 2),
        "alert_level": alert_level,
        "source": source
    }
    
    logger.info(
        f"Detection: {result} (Confidence: {confidence:.2f}%) via {source}",
        extra=extra
    )


def log_error(logger, error_message, error_type="SYSTEM_ERROR", source="system"):
    """
    Log an error event
    
    Args:
        logger: Logger instance
        error_message (str): Error description
        error_type (str): Type of error
        source (str): Source of error
    """
    extra = {
        "error_type": error_type,
        "source": source
    }
    
    logger.error(f"{error_type}: {error_message}", extra=extra)
