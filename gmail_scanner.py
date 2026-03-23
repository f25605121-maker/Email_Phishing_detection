import os
import pickle
import base64
import re
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
from config import Config

# --- CONFIGURATION ---
# If modifying these scopes, delete the file token.json.
SCOPES = ['https://www.googleapis.com/auth/gmail.readonly']

# --- ML SETUP ---
def load_model():
    print("Loading ML models...")
    try:
        with open(Config.MODEL_PATH, 'rb') as f:
            model = pickle.load(f)
        with open(Config.VECTORIZER_PATH, 'rb') as f:
            vectorizer = pickle.load(f)
        return model, vectorizer
    except FileNotFoundError:
        print(f"Error: Model files not found. Ensure '{Config.MODEL_PATH}' and '{Config.VECTORIZER_PATH}' exist in the directory.")
        return None, None

def preprocess_text(text):
    """
    Cleans text: lowercase, remove URLs/special chars, stopwords.
    """
    try:
        stop_words = set(stopwords.words(Config.STOPWORDS_LANGUAGE))
    except LookupError:
        nltk.download('stopwords', quiet=True)
        stop_words = set(stopwords.words(Config.STOPWORDS_LANGUAGE))
        
    text = str(text).lower()
    text = re.sub(r"http\S+|www\S+", "", text) # Remove URLs
    text = re.sub(r"[^a-z\s]", "", text)       # Remove special chars
    try:
        tokens = word_tokenize(text)
    except LookupError:
        nltk.download('punkt_tab', quiet=True)
        tokens = word_tokenize(text)
        
    tokens = [w for w in tokens if w not in stop_words]
    return " ".join(tokens)

def predict_phishing(model, vectorizer, text):
    """
    Returns: (Label, Confidence Score, Alert Level)
    """
    processed = preprocess_text(text)
    features = vectorizer.transform([processed])
    prediction = model.predict(features)[0]
    proba = model.predict_proba(features)[0]
    
    label = "PHISHING" if prediction == 1 else "LEGITIMATE"
    confidence = float(proba[prediction] * 100)  # Use predicted class confidence
    alert_level = "HIGH" if confidence > 70 else "LOW"  # Consistent with detector.py
    return label, confidence, alert_level

# --- GMAIL API MODULE ---
def get_gmail_service():
    """Returns service if authenticated, else None."""
    creds = None
    if os.path.exists('token.json'):
        try:
            creds = Credentials.from_authorized_user_file('token.json', SCOPES)
        except Exception:
            creds = None
            
    if creds and creds.valid:
        return build('gmail', 'v1', credentials=creds)
        
    if creds and creds.expired and creds.refresh_token:
        try:
            creds.refresh(Request())
            # Save the credentials for the next run
            with open('token.json', 'w') as token:
                token.write(creds.to_json())
            return build('gmail', 'v1', credentials=creds)
        except Exception:
            pass # Refresh failed logic handled by caller (auth needed)
            
    return None

def create_auth_flow(redirect_uri):
    if not os.path.exists('credentials.json'):
         # Raise error to be caught by app.py
        raise FileNotFoundError("FILE_MISSING: credentials.json is missing.")
        
    flow = InstalledAppFlow.from_client_secrets_file('credentials.json', SCOPES)
    flow.redirect_uri = redirect_uri
    return flow

def save_credentials(creds):
    with open('token.json', 'w') as token:
        token.write(creds.to_json())

def get_email_body(payload):
    """
    Recursively extracts plain text body from email payload.
    """
    body = ""
    try:
        if 'parts' in payload:
            for part in payload['parts']:
                if part['mimeType'] == 'text/plain':
                    data = part['body'].get('data')
                    if data:
                        body += base64.urlsafe_b64decode(data).decode()
                elif 'parts' in part: # Nested parts
                    body += get_email_body(part)
        else:
            # Fallback for simple emails
            data = payload['body'].get('data')
            if data:
                body = base64.urlsafe_b64decode(data).decode()
    except Exception as e:
        pass
    return body

def fetch_gmail_messages(service, model, vectorizer, count=20):
    """
    Fetches emails and returns a list of dicts for the web UI.
    Now supports higher counts and provides structured output.
    """
    print(f"\n--- 📡 Deep Scan: {count} Emails via Gmail API ---\n")
    results_list = []
    
    try:
        # Fetch message IDs
        results = service.users().messages().list(userId='me', labelIds=['INBOX'], maxResults=count).execute()
        messages = results.get('messages', [])

        if not messages:
            return []

        for msg in messages:
            try:
                # Get full message content
                txt = service.users().messages().get(userId='me', id=msg['id']).execute()
                payload = txt['payload']
                headers = payload['headers']

                # Extract Meta
                subject = next((h['value'] for h in headers if h['name'] == 'Subject' or h['name'] == 'subject'), "No Subject")
                sender = next((h['value'] for h in headers if h['name'] == 'From' or h['name'] == 'from'), "Unknown")
                date = next((h['value'] for h in headers if h['name'] == 'Date' or h['name'] == 'date'), "Unknown")
                
                # Extract Body
                body = get_email_body(payload)
                if not body:
                    body = subject # Fallback if body is empty or HTML only
                
                # ML Analysis
                label, conf, alert = predict_phishing(model, vectorizer, body)
                
                results_list.append({
                    "id": msg['id'],
                    "subject": subject,
                    "sender": sender,
                    "date": date,
                    "preview": body[:150] + "...", # Slightly longer preview
                    "full_body": body[:1000],        # Cap body for transit
                    "result": label,
                    "confidence": conf, # Already percentage from predict_phishing
                    "alert": alert
                })
                
            except Exception as e:
                print(f"Error parsing msg {msg.get('id')}: {e}")
                continue
                
    except Exception as e:
        print(f"API Error: {e}")
        return None
        
    return results_list

def get_user_profile(service):
    """
    Fetches the profile info (emailAddress) for the current user.
    """
    try:
        profile = service.users().getProfile(userId='me').execute()
        return profile.get('emailAddress', 'Unknown')
    except Exception as e:
        print(f"Error fetching profile: {e}")
        return "Unknown"

def get_inbox_stats(service, model, vectorizer, scan_limit=50):
    """
    Calculates total inbox count and scans a sample for phishing.
    """
    try:
        # 1. Get total inbox count from label
        label = service.users().labels().get(userId='me', id='INBOX').execute()
        total_count = label.get('messagesTotal', 0)
        
        # 2. Scan recent emails for phishing
        results = fetch_gmail_messages(service, model, vectorizer, count=scan_limit)
        phishing_count = sum(1 for r in results if r['result'] == "PHISHING") if results else 0
        
        return {
            "total_inbox": total_count,
            "phishing_detected": phishing_count,
            "scan_limit": len(results) if results else 0
        }
    except Exception as e:
        print(f"Error getting stats: {e}")
        return {"total_inbox": 0, "phishing_detected": 0, "scan_limit": 0}

# --- MAIN ---
if __name__ == "__main__":
    print("Initialize System...")
    model, vec = load_model()
    
    if model:
        print("Authenticating with Google...")
        service = get_gmail_service()
        if service:
            print("Scanning inbox...")
            results = fetch_gmail_messages(service, model, vec, count=10)
            if results:
                print(f"Found {len(results)} emails")
            else:
                print("No emails found or error occurred")
        else:
            print("Authentication needed. Please authenticate via the web UI.")
