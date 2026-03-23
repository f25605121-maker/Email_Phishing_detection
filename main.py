import pandas as pd
import re
import nltk
import joblib
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
import matplotlib.pyplot as plt
import seaborn as sns
from config import Config
from logger import setup_logger

logger = setup_logger("phishing_detection.training")

# Load dataset
logger.info("Loading dataset...")
try:
    df = pd.read_csv("archive (1)/phishing_email.csv")
except FileNotFoundError:
    logger.error("Dataset not found at archive (1)/phishing_email.csv")
    raise

# Validate required columns
required_columns = ['text_combined', 'label']
for col in required_columns:
    if col not in df.columns:
        logger.error(f"Required column '{col}' not found in dataset. Available columns: {list(df.columns)}")
        raise ValueError(f"Missing required column: {col}")

# Validate label values
valid_labels = {0, 1}
if not df['label'].isin(valid_labels).all():
    logger.error(f"Invalid label values found. Expected {valid_labels}, got {set(df['label'].unique())}")
    raise ValueError("Labels must be 0 (Legitimate) or 1 (Phishing)")

logger.info(f"Dataset loaded: {len(df)} emails with {len(df[df['label']==1])} phishing, {len(df[df['label']==0])} legitimate")

nltk.download('punkt_tab', quiet=True)
nltk.download('stopwords', quiet=True)

stop_words = set(stopwords.words(Config.STOPWORDS_LANGUAGE))

# Clean text
def clean_text(text):
    if isinstance(text, str):
        text = text.lower()
        text = re.sub(r"http\S+|www\S+", "", text)
        text = re.sub(r"[^a-z\s]", "", text)
        tokens = word_tokenize(text)
        tokens = [w for w in tokens if w not in stop_words]
        return " ".join(tokens)
    return ""

logger.info("Cleaning text data...")
df['clean_text'] = df['text_combined'].apply(clean_text)

# TF-IDF
logger.info(f"Extracting TF-IDF features (max_features={Config.TFIDF_MAX_FEATURES})...")
vectorizer = TfidfVectorizer(max_features=Config.TFIDF_MAX_FEATURES)
X = vectorizer.fit_transform(df['clean_text'])

# Labels
y = df['label']

# Split
logger.info("Splitting data into train/test sets...")
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

# -------------------------
# Train Model
# -------------------------
logger.info("Training Logistic Regression model...")
model = LogisticRegression(max_iter=1000)
model.fit(X_train, y_train)

# Predictions
logger.info("Generating predictions...")
y_pred = model.predict(X_test)

# Evaluation
accuracy = accuracy_score(y_test, y_pred)
logger.info(f"Accuracy: {accuracy:.4f} ({accuracy*100:.2f}%)")
logger.info("\nClassification Report:\n")
print(classification_report(y_test, y_pred))

# -------------------------
# Test with custom email
# -------------------------

test_email = """
Dear user,

Your account has been suspended due to suspicious activity.
Click the link below to verify your account immediately:
http://secure-login-now.com

Failure to verify will result in permanent suspension.
"""

logger.info("Testing with custom email...")
# Clean input
clean_test_email = clean_text(test_email)

# Vectorize
test_vector = vectorizer.transform([clean_test_email])

# Predict
prediction = model.predict(test_vector)[0]

if prediction == 1:
    logger.warning("⚠️ PHISHING EMAIL DETECTED")
    print("\n⚠️ PHISHING EMAIL DETECTED")
else:
    logger.info("✅ LEGITIMATE EMAIL")
    print("\n✅ LEGITIMATE EMAIL")

# -------------------------
# Confusion Matrix
# -------------------------

logger.info("Generating confusion matrix...")
# Predict on test data
y_pred_test = model.predict(X_test)

# Accuracy
accuracy = accuracy_score(y_test, y_pred_test)
logger.info(f"Model Accuracy: {accuracy:.4f}")
print(f"\n\nModel Accuracy: {accuracy}")

# Classification report
print("\nClassification Report:\n")
print(classification_report(y_test, y_pred_test))

# Confusion Matrix
cm = confusion_matrix(y_test, y_pred_test)

plt.figure(figsize=(6, 4))
sns.heatmap(cm, annot=True, fmt="d", cmap="Blues",
            xticklabels=["Legitimate", "Phishing"],
            yticklabels=["Legitimate", "Phishing"])
plt.xlabel("Predicted")
plt.ylabel("Actual")
plt.title("Confusion Matrix - Phishing Detection")
plt.show()

# -------------------------
# Save Model & Vectorizer
# -------------------------
logger.info(f"Saving model to {Config.MODEL_PATH}...")
joblib.dump(model, Config.MODEL_PATH)
logger.info(f"Saving vectorizer to {Config.VECTORIZER_PATH}...")
joblib.dump(vectorizer, Config.VECTORIZER_PATH)

logger.info("✅ Model and vectorizer saved successfully!")
