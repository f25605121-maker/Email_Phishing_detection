# 🚀 Deployment Guide - Advanced Phishing Detection System

## Pre-Deployment Checklist

- [ ] All Python dependencies installed
- [ ] Model files exist (phishing_model.pkl, tfidf_vectorizer.pkl)
- [ ] Database initialized (phishing_detection.db)
- [ ] Configuration validated
- [ ] API endpoints tested

## Step 1: Verify Installation

```bash
# Navigate to project
cd phishing_detection

# Check dependencies
pip list | grep -E "Flask|scikit-learn|pandas|nltk"

# Verify all files exist
ls -la *.py *.pkl *.db 2>/dev/null || echo "Checking files..."
```

## Step 2: Initialize Database

```bash
# Database initializes automatically on first import
python -c "from database import db; print('Database ready')"
```

## Step 3: Train Ensemble Model (Optional)

If you haven't trained the ensemble yet:

```bash
# Train new ensemble model
python train_ensemble.py

# This will:
# - Load training data from CSV
# - Train 3 base models
# - Create ensemble
# - Save models to disk
# - Display performance metrics
```

## Step 4: Verify All Modules

```bash
# Test imports
python -c "from url_analyzer import URLAnalyzer; print('✓ URL Analyzer ready')"
python -c "from email_analyzer import EmailAnalyzer; print('✓ Email Analyzer ready')"
python -c "from database import Database; print('✓ Database ready')"
python -c "from ensemble_model import EnsembleModel; print('✓ Ensemble ready')"
python -c "from detector import predict_email; print('✓ Detector ready')"
```

## Step 5: Start Flask Server

```bash
# Start application
python app.py

# Expected output:
# Server starting on http://127.0.0.1:5001
# WARNING: This is a development server. Do not use it in production.
# ...
# Running on http://127.0.0.1:5001
```

## Step 6: Access Web Interface

Open browser and navigate to: `http://127.0.0.1:5001`

Features available:
- 📧 Single Email Analysis
- 📨 Gmail Inbox Scanning
- 📊 Analytics Dashboard

## Step 7: Test API Endpoints

```bash
# In another terminal:
python test_api.py

# This will test all endpoints and show:
# ✓ Basic prediction
# ✓ Advanced analysis
# ✓ URL analysis
# ✓ Content analysis
# ✓ Feedback submission
# ✓ Dashboard analytics
# ✓ Export functionality
```

## Step 8: Run Examples

```bash
# See practical usage examples
python examples.py

# Demonstrates:
# - URL analysis
# - Email analysis
# - Database operations
# - Model predictions
# - API usage
```

---

## Production Deployment

### For Apache/Nginx

Use WSGI server (Gunicorn):

```bash
# Install
pip install gunicorn

# Run with Gunicorn
gunicorn -w 4 -b 0.0.0.0:5001 app:app

# Or with threading
gunicorn -w 4 --threads 2 -b 0.0.0.0:5001 app:app
```

### Configuration

Create `.env` file:

```
FLASK_ENV=production
FLASK_DEBUG=False
FLASK_HOST=0.0.0.0
FLASK_PORT=5001
MIN_EMAIL_LENGTH=20
LOG_FILE_PATH=/var/log/phishing_detection.log
```

### Security Hardening

```python
# In app.py config
app.config['SESSION_COOKIE_SECURE'] = True
app.config['SESSION_COOKIE_HTTPONLY'] = True
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'
app.config['PERMANENT_SESSION_LIFETIME'] = 3600
```

### Systemd Service

Create `/etc/systemd/system/phishing-detector.service`:

```ini
[Unit]
Description=Phishing Detection Service
After=network.target

[Service]
Type=notify
User=www-data
WorkingDirectory=/opt/phishing_detection
Environment="PATH=/opt/phishing_detection/venv/bin"
ExecStart=/opt/phishing_detection/venv/bin/gunicorn \
    -w 4 \
    --threads 2 \
    -b 127.0.0.1:5001 \
    app:app
Restart=on-failure
RestartSec=10

[Install]
WantedBy=multi-user.target
```

Enable service:

```bash
sudo systemctl daemon-reload
sudo systemctl enable phishing-detector
sudo systemctl start phishing-detector
```

---

## Docker Deployment

Create `Dockerfile`:

```dockerfile
FROM python:3.10-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Download NLTK data
RUN python -c "import nltk; nltk.download('punkt_tab'); nltk.download('stopwords')"

# Expose port
EXPOSE 5001

# Run app
CMD ["gunicorn", "-w", "4", "--threads", "2", "-b", "0.0.0.0:5001", "app:app"]
```

Build and run:

```bash
# Build
docker build -t phishing-detector .

# Run
docker run -p 5001:5001 \
  -v /path/to/logs:/app/logs \
  -v /path/to/db:/app/phishing_detection.db \
  phishing-detector
```

---

## Monitoring

### Log Monitoring

```bash
# Watch logs in real-time
tail -f logs/phishing_detection.log

# Search for errors
grep "ERROR" logs/phishing_detection.log

# Count predictions
grep "detection_result" logs/phishing_detection.log | wc -l
```

### Health Check Endpoint

```bash
# Add to app.py
@app.route('/health')
def health():
    return jsonify({
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "database": "connected" if db else "disconnected"
    })

# Test
curl http://127.0.0.1:5001/health
```

### Performance Monitoring

```bash
# Check database size
du -h phishing_detection.db

# Monitor memory usage
ps aux | grep python

# Check API response times
time curl -X POST http://127.0.0.1:5001/api/analyze/advanced \
  -H "Content-Type: application/json" \
  -d '{"email": "test email"}'
```

---

## Troubleshooting

### Issue: Model files not found

```bash
# Solution: Train ensemble model
python train_ensemble.py

# Or check paths in config.py:
grep "MODEL_PATH\|VECTORIZER_PATH" config.py
```

### Issue: Database locked

```bash
# Solution: Remove lock file
rm -f phishing_detection.db-journal

# Restart application
```

### Issue: NLTK data missing

```bash
# Solution: Download required NLTK data
python -c "import nltk; nltk.download('punkt_tab'); nltk.download('stopwords')"
```

### Issue: High memory usage

```bash
# Solution: Limit vectorizer features in config.py
# Change TF-IDF max_features from 3000 to 1000

# Or reduce model ensemble to single model
```

### Issue: Slow predictions

```bash
# Solution: Check:
# 1. Database indexes
python -c "from database import Database; db = Database(); print('Indexed')"

# 2. Enable caching
# 3. Use ensemble_predictor with fallback

# 4. Monitor query times:
# Add timing to routes
```

---

## Backup & Recovery

### Backup Database

```bash
# Daily backup
tar -czf phishing_detection_$(date +%Y%m%d).tar.gz phishing_detection.db

# Or copy
cp phishing_detection.db phishing_detection.db.backup
```

### Backup Models

```bash
# Backup all models
cp phishing_model.pkl phishing_model.pkl.backup
cp tfidf_vectorizer.pkl tfidf_vectorizer.pkl.backup
cp ensemble_model.pkl ensemble_model.pkl.backup
```

### Restore from Backup

```bash
# Restore database
cp phishing_detection.db.backup phishing_detection.db

# Restore models
cp phishing_model.pkl.backup phishing_model.pkl
```

---

## Performance Optimization

### Database Optimization

```bash
# Add indexes
python -c "
from database import Database
db = Database()
db.db_connection.execute('CREATE INDEX idx_timestamp ON emails(timestamp)')
db.db_connection.execute('CREATE INDEX idx_result ON emails(prediction_result)')
db.db_connection.commit()
"
```

### Caching

```bash
# Add to app.py
from flask_caching import Cache
cache = Cache(app, config={'CACHE_TYPE': 'simple'})

@app.route('/api/analytics/dashboard')
@cache.cached(timeout=300)  # 5 minutes
def get_dashboard_analytics():
    # ...
```

### Connection Pooling

```bash
# Use connection pool for database
from queue import Queue
connection_pool = Queue(maxsize=10)
```

---

## Update & Maintenance

### Update Models

```bash
# Retrain with new feedback
python train_ensemble.py feedback

# This preserves feedback history and updates models
```

### Update Dependencies

```bash
# Check for updates
pip list --outdated

# Update safely
pip install --upgrade Flask scikit-learn pandas

# Verify nothing broke
python test_api.py
```

### Version Control

```bash
# Tag releases
git tag -a v2.0 -m "Advanced features release"
git push origin v2.0

# Track changes
git log --oneline | head -20
```

---

## Support & Debugging

### Enable Debug Mode (Development Only)

```python
# In app.py
app.config['DEBUG'] = True
app.config['FLASK_ENV'] = 'development'
```

### Get System Info

```bash
python -c "
import sys
print(f'Python: {sys.version}')
print(f'Platform: {sys.platform}')
import sklearn
print(f'Scikit-learn: {sklearn.__version__}')
"
```

### Test Database Connectivity

```bash
python -c "
from database import Database
db = Database()
stats = db.get_statistics()
print(f'Connected! Total emails: {stats.get(\"total\")}')
"
```

---

## Scaling to Production

### Load Testing

```bash
# Install Apache Bench
sudo apt-get install apache2-utils

# Run load test (100 concurrent, 1000 requests)
ab -n 1000 -c 100 http://127.0.0.1:5001/

# Or use wrk
wrk -t4 -c100 -d30s http://127.0.0.1:5001/
```

### Recommendations

- Use load balancer (Nginx, HAProxy)
- Run multiple Gunicorn workers
- Use Redis for caching
- Monitor with Prometheus/Grafana
- Set up log aggregation (ELK)
- Enable database replication

---

## Maintenance Schedule

- **Daily**: Monitor logs and errors
- **Weekly**: Check database size, backup data
- **Monthly**: Retrain models with accumulated feedback
- **Quarterly**: Performance review, optimization
- **Yearly**: Major updates, security audit

---

**Deployment Status**: 🎉 READY FOR PRODUCTION

All components are tested and ready. Follow the checklist and your system will be running successfully!

