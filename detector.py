"""
Unified Phishing Detection Module
Consolidates detection logic from live_detection.py and live_detector.py
"""
import re
import nltk
import joblib
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
from config import Config
from logger import setup_logger

# Download required NLTK data
try:
    nltk.data.find('tokenizers/punkt_tab')
except LookupError:
    nltk.download('punkt_tab', quiet=True)

try:
    nltk.data.find('corpora/stopwords')
except LookupError:
    nltk.download('stopwords', quiet=True)

logger = setup_logger(__name__)

# Load model and vectorizer
try:
    model = joblib.load(Config.MODEL_PATH)
    vectorizer = joblib.load(Config.VECTORIZER_PATH)
    logger.info(f"Model loaded from {Config.MODEL_PATH}")
    logger.info(f"Vectorizer loaded from {Config.VECTORIZER_PATH}")
except FileNotFoundError as e:
    logger.error(f"Failed to load model or vectorizer: {e}")
    raise

stop_words = set(stopwords.words(Config.STOPWORDS_LANGUAGE))


def clean_text(text):
    """
    Clean and preprocess email text
    
    Args:
        text (str): Raw email text
        
    Returns:
        str: Cleaned text ready for vectorization
    """
    if not isinstance(text, str):
        return ""
    
    # Convert to lowercase
    text = text.lower()
    
    # Remove URLs
    text = re.sub(r"http\S+|www\S+", "", text)
    
    # Remove special characters and numbers
    text = re.sub(r"[^a-z\s]", "", text)
    
    # Tokenization
    tokens = word_tokenize(text)
    
    # Remove stopwords
    tokens = [w for w in tokens if w not in stop_words]
    
    return " ".join(tokens)


def predict_email(email_text, return_probability=False):
    """
    Predict whether an email is phishing or legitimate
    
    Args:
        email_text (str): Email content to analyze
        return_probability (bool): If True, return full probability distribution
        
    Returns:
        dict: Detection result with keys:
            - result: "PHISHING" or "LEGITIMATE"
            - confidence: Confidence percentage (0-100)
            - alert: Alert level ("HIGH" or "LOW")
            - probability: (optional) Full probability [legitimate_prob, phishing_prob]
    """
    if not email_text or len(email_text.strip()) < Config.MIN_EMAIL_LENGTH or len(email_text.strip().split()) < 3:
        return {
            "result": "LEGITIMATE",
            "confidence": 100.0,
            "alert": "LOW",
            "reason": "Email too short to analyze"
        }
    
    try:
        # Clean text
        cleaned = clean_text(email_text)
        
        if not cleaned:
            return {
                "result": "LEGITIMATE",
                "confidence": 100.0,
                "alert": "LOW",
                "reason": "No meaningful content after cleaning"
            }
        
        # Vectorize
        vector = vectorizer.transform([cleaned])
        
        # Predict
        prediction = model.predict(vector)[0]
        probabilities = model.predict_proba(vector)[0]
        confidence_value = float(probabilities[prediction] * 100)
        
        # Alert level based on confidence threshold (>70% = HIGH risk)
        alert_level = "HIGH" if confidence_value > 70 else "LOW"
        
        result = {
            "result": "PHISHING" if prediction == 1 else "LEGITIMATE",
            "confidence": confidence_value,
            "alert": alert_level
        }
        
        if return_probability:
            result["probability"] = {
                "legitimate": float(probabilities[0] * 100),
                "phishing": float(probabilities[1] * 100)
            }
        
        return result
        
    except Exception as e:
        logger.error(f"Prediction error: {str(e)}", extra={"error_type": "PREDICTION_ERROR"})
        return {
            "result": "ERROR",
            "confidence": 0.0,
            "alert": "UNKNOWN",
            "error": str(e)
        }


def batch_predict_emails(email_list, return_probability=False):
    """
    Predict multiple emails in batch
    
    Args:
        email_list (list): List of email texts
        return_probability (bool): If True, return full probability distribution
        
    Returns:
        list: List of prediction results
    """
    results = []
    for email in email_list:
        results.append(predict_email(email, return_probability))
    return results


def interactive_detection():
    """
    Run interactive detection mode (CLI)
    Allows users to input emails and get real-time predictions
    """
    print("\n🔴 Live Phishing Detection Started")
    print("Type an email (or 'exit' to stop)\n")
    
    while True:
        try:
            email = input("📩 Incoming Email: ")
            
            if email.lower() == "exit":
                print("\n✅ Detection stopped.")
                break
            
            result = predict_email(email, return_probability=True)
            
            if result.get("error"):
                print(f"❌ Error: {result['error']}\n")
                continue
            
            if result["result"] == "PHISHING":
                print(f"⚠️  PHISHING EMAIL DETECTED!")
                print(f"   Confidence: {result['confidence']:.2f}%")
                print(f"   Phishing Probability: {result['probability']['phishing']:.2f}%\n")
            else:
                print(f"✅ Legitimate Email")
                print(f"   Confidence: {result['confidence']:.2f}%")
                print(f"   Legitimate Probability: {result['probability']['legitimate']:.2f}%\n")
                
        except KeyboardInterrupt:
            print("\n\n✅ Detection stopped.")
            break
        except Exception as e:
            logger.error(f"Interactive detection error: {str(e)}")
            print(f"❌ Error: {str(e)}\n")


if __name__ == "__main__":
    interactive_detection()
