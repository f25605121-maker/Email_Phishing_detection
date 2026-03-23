# Phishing Detection System - Setup & Usage Guide

## ✨ Recent Improvements

This project has been refactored with the following enhancements:

1. **Code Organization**: Consolidated detector modules into unified `detector.py`
2. **Configuration Management**: Centralized config with `.env` file support
3. **Structured Logging**: JSON-formatted logs for forensic analysis
4. **Unit Tests**: Comprehensive test suite for detector functionality
5. **Dependency Management**: `requirements.txt` for easy setup
6. **Security**: `.gitignore` and `.env.example` for credential safety

---

## 📋 Prerequisites

- Python 3.8+
- pip or conda

---

## 🚀 Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure Environment

Copy the example environment file and customize as needed:

```bash
cp .env.example .env
```

Edit `.env` with your settings (optional - defaults work fine):

```env
FLASK_ENV=development
FLASK_DEBUG=True
FLASK_HOST=127.0.0.1
FLASK_PORT=5001
LOG_LEVEL=INFO
```

### 3. Prepare Logs Directory

```bash
mkdir -p logs
```

### 4. Train Model (if needed)

```bash
python main.py
```

### 5. Run the Web Application

```bash
python app.py
```

Visit: `http://127.0.0.1:5001`

### 6. Run CLI Detection (Interactive)

```bash
python detector.py
```

---

## 📁 Project Structure

```
phishing_detection/
├── app.py                    # Flask web application
├── detector.py               # Unified detection module
├── config.py                 # Configuration management
├── logger.py                 # Structured logging
├── main.py                   # Model training script
├── requirements.txt          # Python dependencies
├── .env.example              # Environment template
├── .gitignore                # Git ignore rules
├── templates/
│   └── index.html           # Web UI
├── logs/                    # Detection logs (JSON-formatted)
├── tests/
│   └── test_detector.py     # Unit tests
├── gmail_scanner.py         # Gmail integration
├── imap_connector.py        # IMAP integration
└── archive (1)/             # Training datasets
```

---

## 🔧 Configuration

### Using Environment Variables

Create a `.env` file based on `.env.example`:

```env
# Model Configuration
MODEL_PATH=phishing_model.pkl
VECTORIZER_PATH=tfidf_vectorizer.pkl
TFIDF_MAX_FEATURES=3000

# Flask Configuration
FLASK_ENV=development
FLASK_DEBUG=True
FLASK_HOST=127.0.0.1
FLASK_PORT=5001

# Logging Configuration
LOG_FILE_PATH=logs/alerts.log
LOG_LEVEL=INFO

# Detection Configuration
CONFIDENCE_THRESHOLD=0.5
```

### Using Config Object

```python
from config import Config

# Access settings
print(Config.MODEL_PATH)
print(Config.FLASK_PORT)
print(Config.LOG_LEVEL)
```

---

## 🧪 Running Tests

```bash
# Run all tests
python -m pytest tests/

# Run specific test file
python -m pytest tests/test_detector.py

# Run with verbose output
python -m pytest tests/ -v

# Run with coverage
python -m pytest tests/ --cov=detector
```

### Test Coverage

- **Text Cleaning**: URL removal, special character handling, stopword removal
- **Email Prediction**: Structure, confidence range, probability distribution
- **Batch Processing**: Multiple email handling
- **Edge Cases**: Long emails, unicode, special characters

---

## 📊 Logging

### Log Format

Logs are stored in JSON format for better analysis:

```json
{
  "timestamp": "2026-01-29T15:30:45.123456",
  "level": "INFO",
  "logger": "phishing_detection.app",
  "message": "Detection: PHISHING (Confidence: 95.32%) via web_api",
  "email_preview": "Verify your account immediately...",
  "detection_result": "PHISHING",
  "confidence": 95.32,
  "alert_level": "HIGH",
  "source": "web_api"
}
```

### Using the Logger

```python
from logger import setup_logger, log_detection

logger = setup_logger(__name__)

# Log a detection event
log_detection(
    logger,
    email_preview="Verify your account...",
    result="PHISHING",
    confidence=95.32,
    source="web_api",
    alert_level="HIGH"
)

# Log errors
logger.error("Failed to load model", extra={"error_type": "MODEL_ERROR"})
```

---

## 🔍 Using the Detector Module

### Single Email Prediction

```python
from detector import predict_email

result = predict_email("Your account needs verification")
print(result)
# Output: {
#     "result": "PHISHING",
#     "confidence": 95.32,
#     "alert": "HIGH"
# }
```

### Batch Prediction

```python
from detector import batch_predict_emails

emails = [
    "Verify your account now!",
    "Meeting rescheduled to tomorrow",
    "Claim your prize immediately"
]

results = batch_predict_emails(emails)
for email, result in zip(emails, results):
    print(f"{email[:50]}... → {result['result']}")
```

### With Probability Distribution

```python
result = predict_email("Test email", return_probability=True)
print(result['probability'])
# Output: {
#     "legitimate": 45.68,
#     "phishing": 54.32
# }
```

---

## 🌐 Web API Endpoints

### POST `/predict`

Predict a single email

**Request:**
```json
{
  "email": "Your email content here"
}
```

**Response:**
```json
{
  "result": "PHISHING",
  "confidence": 95.32,
  "alert": "HIGH"
}
```

### GET `/logs`

Get recent detection logs

**Response:**
```json
{
  "logs": [
    "JSON log entry...",
    "..."
  ]
}
```

### GET `/stats`

Get detection statistics

**Response:**
```json
{
  "total": 1234,
  "phishing": 256,
  "legitimate": 978,
  "phishing_rate": 20.74
}
```

### GET `/scan_gmail`

Scan recent Gmail messages (requires credentials)

**Response:**
```json
{
  "total": 10,
  "phishing_count": 2,
  "emails": [
    {
      "id": "...",
      "subject": "...",
      "sender": "...",
      "result": "PHISHING",
      "confidence": 92.45,
      "alert": "HIGH"
    }
  ]
}
```

### POST `/scan_inbox`

Scan IMAP inbox (Outlook, Gmail, etc.)

**Request:**
```json
{
  "server": "imap.gmail.com",
  "email": "user@example.com",
  "password": "app_password",
  "limit": 10
}
```

---

## 🔐 Security Notes

1. **Credentials**: Never commit `credentials.json` or `token.json`
   - They're in `.gitignore` by default
   - Use `.env` for sensitive settings

2. **Environment Variables**: Use `.env` file for local development
   - Supported by `python-dotenv`
   - Not committed to version control

3. **API Passwords**: Use app-specific passwords, not main account password

---

## 📊 Model Performance

| Metric | Value |
|--------|-------|
| Accuracy | 97.72% |
| Precision (Phishing) | 0.98 |
| Recall (Phishing) | 0.98 |
| F1-Score | 0.98 |
| Processing Time | <1s per email |

---

## 🛠️ Troubleshooting

### Model Not Found

```
FileNotFoundError: phishing_model.pkl not found
```

**Solution**: Train the model first:
```bash
python main.py
```

### Port Already in Use

```
OSError: [Errno 48] Address already in use
```

**Solution**: Change port in `.env`:
```env
FLASK_PORT=5002
```

Or kill the existing process:
```bash
# On Windows PowerShell
Get-Process python | Stop-Process
```

### Import Errors

```
ModuleNotFoundError: No module named 'flask'
```

**Solution**: Install dependencies:
```bash
pip install -r requirements.txt
```

---

## 📝 Development

### Adding New Features

1. Update `detector.py` for model logic
2. Add tests in `tests/test_detector.py`
3. Update `app.py` for new endpoints
4. Update this README with new features

### Code Style

- Follow PEP 8
- Add docstrings to functions
- Use type hints where applicable

### Running Linting

```bash
# Install pylint
pip install pylint

# Check code
pylint *.py
```

---

## 📞 Support

For issues or questions:
1. Check the logs in `logs/alerts.log`
2. Review test output: `pytest tests/ -v`
3. Check `.env` configuration
4. Review console output for error messages

---

## 📄 License

This project is provided as-is for educational purposes.

---

## 🎯 Next Steps

- [ ] Add database support for log persistence
- [ ] Implement real-time email monitoring
- [ ] Add dashboard with visualizations
- [ ] Integrate threat intelligence feeds
- [ ] Add model versioning and automatic updates
- [ ] Implement API authentication/rate limiting
