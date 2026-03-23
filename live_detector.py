import time
import re
import nltk
import joblib
from datetime import datetime

from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize

# Load model & vectorizer
model = joblib.load("phishing_model.pkl")
vectorizer = joblib.load("tfidf_vectorizer.pkl")

nltk.download('punkt_tab')
nltk.download('stopwords')

stop_words = set(stopwords.words('english'))

def clean_text(text):
    text = text.lower()
    text = re.sub(r"http\S+|www\S+", "", text)
    text = re.sub(r"[^a-z\s]", "", text)
    tokens = word_tokenize(text)
    tokens = [w for w in tokens if w not in stop_words]
    return " ".join(tokens)

# Simulated live emails
live_emails = [
    "Dear user, your account has been suspended. Click to verify.",
    "Hi team, the meeting is postponed to tomorrow.",
    "Urgent! Your bank account needs immediate verification.",
    "Please review the attached assignment.",
    "You won a prize! Click here to claim now."
]

log_file = "logs/alerts.log"

print("🔴 IDS Live Phishing Detection Started...\n")

for email in live_emails:
    cleaned = clean_text(email)
    vector = vectorizer.transform([cleaned])
    prediction = model.predict(vector)[0]

    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    if prediction == 1:
        status = "PHISHING"
        alert = "HIGH"
        print(f"[{timestamp}] ⚠️ PHISHING DETECTED")
    else:
        status = "LEGITIMATE"
        alert = "LOW"
        print(f"[{timestamp}] ✅ Legitimate Email")

    # Write to log file
    with open(log_file, "a", encoding="utf-8") as f:
        f.write(f"{timestamp} | {status} | Alert:{alert} | {email}\n")

    print(f"📧 Email: {email}\n")
    time.sleep(1)

print("\n✅ All emails processed. Check logs/alerts.log for details.")
