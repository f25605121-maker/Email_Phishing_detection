# QUICK START CARD - Phishing Detection System

## Installation (5 minutes)

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Create environment configuration
cp .env.example .env

# 3. Create logs directory
mkdir -p logs
```

## Running the System

### Option A: Web Application
```bash
python app.py
# Visit: http://127.0.0.1:5001
```

### Option B: Interactive CLI
```bash
python detector.py
# Type emails for real-time detection
```

### Option C: Train Model
```bash
python main.py
# Trains on archive (1)/phishing_email.csv
```

## Using the Detector Module

### Single Email Prediction
```python
from detector import predict_email

result = predict_email("Verify your account now!")
# Output: {"result": "PHISHING", "confidence": 95.32, "alert": "HIGH"}
```

### Multiple Emails (Batch)
```python
from detector import batch_predict_emails

emails = ["email1", "email2", "email3"]
results = batch_predict_emails(emails)
```

### With Probability
```python
result = predict_email("email text", return_probability=True)
# Returns: {"probability": {"legitimate": 40%, "phishing": 60%}}
```

## Configuration

### Environment Variables (.env)
```env
FLASK_PORT=5001
FLASK_DEBUG=True
LOG_LEVEL=INFO
```

### Using Config in Code
```python
from config import Config

print(Config.FLASK_PORT)      # 5001
print(Config.MODEL_PATH)      # phishing_model.pkl
print(Config.LOG_FILE_PATH)   # logs/alerts.log
```

## Logging

### View Logs
```bash
# Text format (for now)
cat logs/alerts.log

# JSON format (future enhancement)
# Logs are automatically in JSON structure
```

### Log a Detection
```python
from logger import setup_logger, log_detection

logger = setup_logger(__name__)
log_detection(logger, preview, result, confidence, source)
```

## Testing

```bash
# Run all tests
python -m pytest tests/ -v

# Run specific test
python -m pytest tests/test_detector.py::TestEmailPrediction -v

# With coverage
python -m pytest tests/ --cov=detector
```

## API Endpoints

### POST /predict
```bash
curl -X POST http://localhost:5001/predict \
  -H "Content-Type: application/json" \
  -d '{"email": "Your email text here"}'
```

### GET /stats
```bash
curl http://localhost:5001/stats
```

### GET /logs
```bash
curl http://localhost:5001/logs
```

### GET /scan_gmail
```bash
curl http://localhost:5001/scan_gmail
# (Requires credentials.json)
```

## File Structure

```
Key Files:
├── detector.py         <- Detection logic
├── config.py          <- Configuration
├── logger.py          <- Logging
├── app.py             <- Web interface
├── main.py            <- Model training
└── tests/
    └── test_detector.py <- Unit tests
```

## Troubleshooting

**Error: Model not found**
```bash
python main.py
```

**Error: Port already in use**
```
Edit .env: FLASK_PORT=5002
```

**Error: Module not found**
```bash
pip install -r requirements.txt
```

## Next Steps

1. Read `SETUP.md` for detailed guide
2. Review `IMPROVEMENTS.md` for changes
3. Check `ARCHITECTURE.md` for system design
4. Review `QUICK_REFERENCE.md` for details

## Key Files Modified
- app.py ✓ Updated with config/logger
- main.py ✓ Updated with config/logger

## New Files Created (10)
- config.py
- logger.py
- detector.py
- .env.example
- .gitignore
- requirements.txt
- tests/test_detector.py
- SETUP.md
- IMPROVEMENTS.md
- IMPLEMENTATION_REPORT.md

## Commands Cheat Sheet

```bash
# Setup
pip install -r requirements.txt
cp .env.example .env

# Run
python app.py              # Web server
python detector.py         # CLI detection
python main.py            # Train model

# Test
python -m pytest tests/ -v

# Verify
python verify_improvements.py

# View
cat logs/alerts.log       # See logs
```

## Performance Metrics
- Detection: <1 second per email
- Accuracy: 97.72%
- Precision: 0.98
- Recall: 0.98
- F1-Score: 0.98

## Support Documents
| Document | Purpose |
|----------|---------|
| SETUP.md | Complete setup guide |
| IMPROVEMENTS.md | Detailed changes |
| ARCHITECTURE.md | System design |
| QUICK_REFERENCE.md | Quick reference |
| IMPLEMENTATION_REPORT.md | Implementation summary |

---
Last Updated: January 29, 2026
Status: All Improvements Applied
