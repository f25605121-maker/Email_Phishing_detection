"""
API Testing and Verification
Test all new advanced features and endpoints
"""
import requests
import json
from datetime import datetime

BASE_URL = "http://127.0.0.1:5001"

# Sample emails for testing
LEGITIMATE_EMAIL = """
From: hr@company.com
Subject: Monthly Newsletter - July 2024

Hi Team,

This is our monthly newsletter with updates on company initiatives.

Best regards,
Human Resources Team
"""

PHISHING_EMAIL = """
From: security@payment-verify.com
Subject: URGENT: Verify Your Account Now!!!

Dear Customer,

Your account has been compromised. Click here immediately to verify:
http://verify-account-now.tk/confirm.php?token=xyz123

Act now or your account will be suspended!

Regards,
Security Team
"""

def test_basic_prediction():
    """Test basic prediction endpoint"""
    print("\n=== Testing Basic Prediction ===")
    
    response = requests.post(
        f"{BASE_URL}/predict",
        json={"email": LEGITIMATE_EMAIL}
    )
    
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    
    return response.json()

def test_advanced_analysis():
    """Test comprehensive analysis with all features"""
    print("\n=== Testing Advanced Analysis ===")
    
    response = requests.post(
        f"{BASE_URL}/api/analyze/advanced",
        json={"email": PHISHING_EMAIL}
    )
    
    print(f"Status: {response.status_code}")
    data = response.json()
    print(f"Basic Prediction: {data.get('basic_prediction', {}).get('result')}")
    print(f"URL Analysis: {data.get('url_analysis', {})}")
    print(f"Email Analysis: {data.get('email_analysis', {})}")
    
    return data

def test_url_analysis():
    """Test URL analysis endpoint"""
    print("\n=== Testing URL Analysis ===")
    
    email_with_urls = """
    Click these links:
    - https://secure.company.com/login
    - http://unsecure.com/verify
    - https://bit.ly/shortlink
    - Visit 192.168.1.1:8080/admin
    """
    
    response = requests.post(
        f"{BASE_URL}/api/analyze/urls",
        json={"email": email_with_urls}
    )
    
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    
    return response.json()

def test_content_analysis():
    """Test email content analysis"""
    print("\n=== Testing Content Analysis ===")
    
    response = requests.post(
        f"{BASE_URL}/api/analyze/content",
        json={"email": PHISHING_EMAIL}
    )
    
    print(f"Status: {response.status_code}")
    data = response.json()
    print(f"Urgency Score: {data.get('urgency_score')}")
    print(f"Phishing Indicators: {len(data.get('phishing_indicators', []))}")
    print(f"Overall Risk: {data.get('overall_risk')}")
    
    return data

def test_feedback_submission():
    """Test feedback submission"""
    print("\n=== Testing Feedback Submission ===")
    
    response = requests.post(
        f"{BASE_URL}/api/feedback",
        json={
            "email_hash": "test_hash_123",
            "actual_label": "PHISHING",
            "predicted_label": "LEGITIMATE",
            "comment": "This was clearly a phishing attempt"
        }
    )
    
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    
    return response.json()

def test_dashboard_analytics():
    """Test dashboard analytics endpoint"""
    print("\n=== Testing Dashboard Analytics ===")
    
    response = requests.get(f"{BASE_URL}/api/analytics/dashboard")
    
    print(f"Status: {response.status_code}")
    data = response.json()
    
    if "statistics" in data:
        print(f"Total Emails: {data['statistics'].get('total')}")
        print(f"Phishing Rate: {data['statistics'].get('phishing_rate')}%")
    
    if "feedback_accuracy" in data:
        print(f"Feedback Accuracy: {json.dumps(data['feedback_accuracy'], indent=2)}")
    
    return data

def test_time_series():
    """Test time-series data endpoint"""
    print("\n=== Testing Time-Series Data ===")
    
    response = requests.get(f"{BASE_URL}/api/analytics/time-series?days=30")
    
    print(f"Status: {response.status_code}")
    data = response.json()
    
    if isinstance(data, list) and len(data) > 0:
        print(f"Data points: {len(data)}")
        print(f"Sample: {data[0]}")
    else:
        print(f"No data or error: {data}")
    
    return data

def test_accuracy_metrics():
    """Test accuracy metrics endpoint"""
    print("\n=== Testing Accuracy Metrics ===")
    
    response = requests.get(f"{BASE_URL}/api/analytics/accuracy")
    
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    
    return response.json()

def test_csv_export():
    """Test CSV export"""
    print("\n=== Testing CSV Export ===")
    
    response = requests.get(f"{BASE_URL}/api/export/csv")
    
    print(f"Status: {response.status_code}")
    print(f"Content-Type: {response.headers.get('Content-Type')}")
    print(f"Size: {len(response.text)} bytes")
    print(f"Preview:\n{response.text[:200]}")
    
    return response.text

def test_report_export():
    """Test comprehensive report export"""
    print("\n=== Testing Report Export ===")
    
    response = requests.get(f"{BASE_URL}/api/export/report")
    
    print(f"Status: {response.status_code}")
    data = response.json()
    
    print(f"Report keys: {list(data.keys())}")
    print(f"Generated: {data.get('generated')}")
    
    return data

def run_all_tests():
    """Run all API tests"""
    print("=" * 60)
    print("API Test Suite - Phishing Detection Advanced Features")
    print("=" * 60)
    print(f"Base URL: {BASE_URL}")
    print(f"Started: {datetime.now()}")
    
    results = {
        "basic_prediction": None,
        "advanced_analysis": None,
        "url_analysis": None,
        "content_analysis": None,
        "feedback": None,
        "dashboard": None,
        "time_series": None,
        "accuracy": None,
        "csv_export": None,
        "report_export": None
    }
    
    try:
        # Test each endpoint
        results["basic_prediction"] = test_basic_prediction()
        results["advanced_analysis"] = test_advanced_analysis()
        results["url_analysis"] = test_url_analysis()
        results["content_analysis"] = test_content_analysis()
        results["feedback"] = test_feedback_submission()
        results["dashboard"] = test_dashboard_analytics()
        results["time_series"] = test_time_series()
        results["accuracy"] = test_accuracy_metrics()
        results["csv_export"] = test_csv_export()
        results["report_export"] = test_report_export()
        
        # Summary
        print("\n" + "=" * 60)
        print("Test Summary")
        print("=" * 60)
        
        success_count = sum(1 for v in results.values() if v is not None)
        print(f"Tests completed: {success_count}/{len(results)}")
        
        return True
        
    except Exception as e:
        print(f"\nERROR: {str(e)}")
        return False

if __name__ == "__main__":
    success = run_all_tests()
    exit(0 if success else 1)
