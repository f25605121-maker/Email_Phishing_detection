"""
Practical Examples: Using Advanced Features
Demonstrates how to use all new capabilities
"""

# Example 1: Using URL Analyzer Directly
print("=" * 60)
print("Example 1: URL Analysis")
print("=" * 60)

from url_analyzer import URLAnalyzer

email = """
Hello,

Please verify your account by clicking here:
https://paypa1.com/verify-account
http://192.168.1.1:8080/admin

Also visit: https://bit.ly/verify123

Best regards
"""

url_analyzer = URLAnalyzer()
urls = url_analyzer.extract_urls(email)
print(f"\nFound URLs: {urls}")

analysis = url_analyzer.analyze_url_list(urls)
print(f"\nURL Analysis Results:")
print(f"  Total URLs: {analysis['total_urls']}")
print(f"  Risk Score: {analysis['risk_score']}")
print(f"  Suspicious URLs: {len(analysis['suspicious_urls'])}")

for url_analysis in analysis.get('details', []):
    print(f"\n  URL: {url_analysis['url']}")
    print(f"    Risk Level: {url_analysis['risk_level']}")
    print(f"    Issues: {url_analysis['issues']}")


# Example 2: Using Email Analyzer
print("\n" + "=" * 60)
print("Example 2: Email Content Analysis")
print("=" * 60)

from email_analyzer import EmailAnalyzer

phishing_email = """
Subject: URGENT ACTION REQUIRED!!!

Dear Customer,

Your account has been compromised and will be closed in 24 hours!

CLICK HERE IMMEDIATELY to confirm your identity:
https://secure-verify.tk/login?token=abc123

Time is running out! Act now!

Regards,
Security Team
"""

email_analyzer = EmailAnalyzer()
analysis = email_analyzer.analyze_email(phishing_email)

print(f"\nUrgency Score: {analysis['urgency_score']} / 100")
print(f"Phishing Indicators Found: {len(analysis['phishing_indicators'])}")
print(f"Suspicious Patterns: {analysis['suspicious_patterns']}")
print(f"Overall Risk: {analysis['overall_risk']} / 100")


# Example 3: Using Database
print("\n" + "=" * 60)
print("Example 3: Database Operations")
print("=" * 60)

from database import Database

db = Database()

# Insert an email analysis
print("\nInserting email record...")
db.insert_email(
    email_hash=hash("sample_email"),
    sender="attacker@fake.com",
    subject="Urgent action required",
    prediction_result="PHISHING",
    confidence=95.5,
    url_analysis='{"risk_score": 85, "urls": 3}'
)

# Get statistics
print("\nRetrieving statistics...")
stats = db.get_statistics()
print(f"Total Emails Analyzed: {stats.get('total')}")
print(f"Phishing Detected: {stats.get('phishing')}")
print(f"Phishing Rate: {stats.get('phishing_rate')}%")

# Get time-series data
print("\nRetrieving 7-day trend...")
time_series = db.get_time_series_data(days=7)
for entry in time_series:
    print(f"  {entry['date']}: {entry['total']} emails ({entry['phishing']} phishing)")


# Example 4: Using Ensemble Model
print("\n" + "=" * 60)
print("Example 4: Ensemble Model Prediction")
print("=" * 60)

try:
    from ensemble_model import ensemble_predictor
    from detector import vectorizer
    
    # Prepare features
    email_text = "Verify your account: http://verify.com"
    features = vectorizer.transform([email_text])
    
    # Predict with ensemble
    result = ensemble_predictor.predict(features)
    print(f"\nEnsemble Prediction Results:")
    print(f"  Prediction: {'PHISHING' if result.get('ensemble_prediction') else 'LEGITIMATE'}")
    print(f"  Confidence: {result.get('ensemble_confidence'):.1f}%")
    print(f"  Phishing Probability: {result.get('phishing_probability'):.1f}%")
    
    print(f"\nIndividual Model Votes:")
    for model_name, pred_data in result.get('individual_models', {}).items():
        print(f"  {model_name}: {pred_data['probability']:.1f}% phishing")
        
except ImportError as e:
    print(f"Ensemble model not yet trained: {e}")
    print("Run 'python train_ensemble.py' first")


# Example 5: Comprehensive Detection Pipeline
print("\n" + "=" * 60)
print("Example 5: Complete Detection Pipeline")
print("=" * 60)

from detector import predict_email

test_email = """
From: noreply@amazon-security.info
Subject: Urgent: Confirm Your Amazon Account

Dear Valued Customer,

We detected unusual activity on your Amazon account.
Please confirm your details immediately by clicking:

https://amaz0n-verify.tk/account/confirm

If you don't verify within 24 hours, your account will be suspended.

Amazon Security Team
"""

print(f"\nAnalyzing email...")
result = predict_email(test_email)

print(f"\nBasic Prediction:")
print(f"  Result: {result['result']}")
print(f"  Confidence: {result['confidence']:.1f}%")
print(f"  Alert Level: {result['alert']}")
print(f"  Probability: {result['probability']:.4f}")


# Example 6: Using with Flask API
print("\n" + "=" * 60)
print("Example 6: API Usage Examples")
print("=" * 60)

print("""
Once Flask server is running (python app.py), you can:

1. Comprehensive Analysis:
   curl -X POST http://127.0.0.1:5001/api/analyze/advanced \\
     -H "Content-Type: application/json" \\
     -d '{"email": "Email content here..."}'

2. Submit Feedback:
   curl -X POST http://127.0.0.1:5001/api/feedback \\
     -H "Content-Type: application/json" \\
     -d '{
       "email_hash": "hash123",
       "actual_label": "PHISHING",
       "predicted_label": "LEGITIMATE",
       "comment": "This was clearly phishing"
     }'

3. Get Dashboard Analytics:
   curl http://127.0.0.1:5001/api/analytics/dashboard

4. Export Statistics:
   curl http://127.0.0.1:5001/api/export/csv > stats.csv

5. Get Time-Series Data:
   curl "http://127.0.0.1:5001/api/analytics/time-series?days=30"
""")


# Example 7: Training with Feedback
print("\n" + "=" * 60)
print("Example 7: Model Retraining")
print("=" * 60)

print("""
To retrain the model with user feedback corrections:

1. Collect user feedback through /api/feedback endpoint
2. Run: python train_ensemble.py feedback
3. This will:
   - Load all feedback from database
   - Apply user corrections to training labels
   - Retrain all three models
   - Save updated ensemble model
   - Automatically use new model on next predictions
""")


print("\n" + "=" * 60)
print("All examples completed!")
print("=" * 60)
