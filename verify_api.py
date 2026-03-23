import requests
import time

try:
    # Test Root
    r = requests.get('http://127.0.0.1:5000/')
    print(f"Root URL Status: {r.status_code}")
    if r.status_code == 200:
        print("Root OK")
    
    # Test Stats
    r = requests.get('http://127.0.0.1:5000/stats')
    print(f"Stats URL Status: {r.status_code}")
    print(f"Stats Response: {r.json()}")

    # Test Prediction (Legit)
    payload = {"email": "Hey, are we still on for lunch?"}
    r = requests.post('http://127.0.0.1:5000/predict', json=payload)
    print(f"Prediction (Legit) Status: {r.status_code}")
    print(f"Prediction (Legit) Response: {r.json()}")

    # Test Prediction (Phishing)
    payload = {"email": "URGENT: Your account has been compromised. Click here to reset password."}
    r = requests.post('http://127.0.0.1:5000/predict', json=payload)
    print(f"Prediction (Phishing) Status: {r.status_code}")
    print(f"Prediction (Phishing) Response: {r.json()}")

except Exception as e:
    print(f"Error: {e}")
