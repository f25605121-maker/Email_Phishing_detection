# System Architecture & Design Documentation
## Real-Time Email Phishing Detection System

---

## 1. SYSTEM ARCHITECTURE

### 1.1 Architecture Overview

The proposed system consists of a machine learning–based phishing detection architecture designed to operate in both offline training and real-time detection modes. 

**Key Components:**

1. **Data Layer**: Email dataset (82,486 labeled emails)
2. **Preprocessing Layer**: NLTK-based text cleaning and normalization
3. **Feature Extraction Layer**: TF-IDF vectorization (3000 features)
4. **Model Layer**: Logistic Regression classifier
5. **Detection Layer**: Real-time prediction engine
6. **Logging Layer**: IDS-style alert logging system

### 1.2 Detailed Architecture Description

The system workflow follows this pipeline:

```
┌─────────────────────────────────────────────────────────────┐
│                    EMAIL INPUT STREAM                        │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│           TEXT PREPROCESSING MODULE                          │
│  - Convert to lowercase                                     │
│  - Remove URLs (http://, www://)                           │
│  - Remove special characters & numbers                      │
│  - Tokenization (word splitting)                           │
│  - Stopword removal (the, is, a, etc.)                     │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│         TF-IDF FEATURE EXTRACTION MODULE                     │
│  - Term Frequency (TF): word frequency in email             │
│  - Inverse Document Frequency (IDF): word importance       │
│  - Output: 3000-dimensional feature vector                 │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│         MACHINE LEARNING CLASSIFIER                          │
│  - Model: Logistic Regression                               │
│  - Training Accuracy: 97.72%                                │
│  - Prediction: 0 (Legitimate) or 1 (Phishing)              │
└────────────────────────┬────────────────────────────────────┘
                         │
                    ┌────┴────┐
                    │          │
                    ▼          ▼
         ┌──────────────────┐  ┌──────────────────┐
         │ LEGITIMATE EMAIL │  │ PHISHING ALERT   │
         │ (Alert: LOW)     │  │ (Alert: HIGH)    │
         └────────┬─────────┘  └────────┬─────────┘
                  │                     │
                  └──────────┬──────────┘
                             │
                             ▼
         ┌────────────────────────────────────┐
         │   ALERT LOGGING SYSTEM             │
         │  - Timestamp: YYYY-MM-DD HH:MM:SS │
         │  - Status: PHISHING / LEGITIMATE   │
         │  - Alert Level: HIGH / LOW         │
         │  - Email Content                   │
         │  - Log File: logs/alerts.log       │
         └────────────────────────────────────┘
```

---

## 2. COMPONENT SPECIFICATIONS

### 2.1 Data Preprocessing
- **Library**: NLTK (Natural Language Toolkit)
- **Techniques Applied**:
  - Lowercase conversion for normalization
  - URL removal using regex: `http\S+|www\S+`
  - Special character removal: `[^a-z\s]`
  - Word tokenization using `word_tokenize()`
  - English stopword filtering (179 stopwords)

### 2.2 Feature Extraction
- **Method**: TF-IDF (Term Frequency-Inverse Document Frequency)
- **Implementation**: scikit-learn `TfidfVectorizer`
- **Parameters**:
  - max_features: 3000 (top 3000 most important words)
  - Uses L2 normalization by default
- **Output**: Sparse matrix (82486 emails × 3000 features)

### 2.3 Machine Learning Classifier
- **Algorithm**: Logistic Regression
- **Framework**: scikit-learn
- **Training Parameters**:
  - max_iter: 1000
  - random_state: 42
  - Train-Test Split: 80-20 (65,988 train / 16,498 test)
  - Stratified split to maintain class balance

### 2.4 Performance Metrics
- **Overall Accuracy**: 97.72%
- **Precision (Class 0 - Legitimate)**: 0.98
- **Recall (Class 0 - Legitimate)**: 0.97
- **Precision (Class 1 - Phishing)**: 0.98
- **Recall (Class 1 - Phishing)**: 0.98
- **F1-Score**: 0.98 (both classes)

---

## 3. OPERATIONAL MODES

### 3.1 Training Mode (Offline)
- Loads 82,486 labeled emails from CSV
- Applies preprocessing to all emails
- Generates TF-IDF features
- Trains Logistic Regression model
- Saves trained model and vectorizer as `.pkl` files

### 3.2 Detection Mode (Real-Time)
- Loads pre-trained model and vectorizer
- Receives incoming emails (simulated stream)
- Preprocesses each email independently
- Converts to TF-IDF feature vector
- Predicts class (0 or 1)
- Logs result with timestamp and severity
- Awaits next email

---

## 4. SYSTEM DEPLOYMENT STACK

```
Operating System: Windows
Python Version: 3.11.6
Virtual Environment: venv

Dependencies:
├── pandas (data manipulation)
├── scikit-learn (ML & metrics)
├── nltk (NLP preprocessing)
├── joblib (model serialization)
├── matplotlib (visualization)
├── seaborn (heatmaps)
└── numpy (numerical operations)

File Structure:
phishing_detection/
├── main.py              (training & evaluation)
├── live_detector.py     (real-time detection)
├── phishing_model.pkl   (trained model)
├── tfidf_vectorizer.pkl (feature vectorizer)
├── logs/
│   └── alerts.log       (detection logs)
├── archive(1)/
│   └── phishing_email.csv (dataset)
└── venv/                (virtual environment)
```

---

## 5. VIVA/PRESENTATION TALKING POINTS

**Q: What does your system do?**
A: "Our system detects phishing emails using machine learning. It preprocesses email text, converts it to numerical features using TF-IDF, and classifies emails as phishing or legitimate with 97.72% accuracy."

**Q: How does preprocessing work?**
A: "We use NLTK to tokenize emails, remove URLs, clean special characters, eliminate stopwords like 'the' and 'is', and normalize text to lowercase. This converts messy emails into clean data."

**Q: Why TF-IDF?**
A: "TF-IDF measures word importance. High-frequency words unique to phishing (like 'verify', 'urgent', 'click') get higher weights, while common words get lower weights. This helps the model identify phishing patterns."

**Q: How is the model trained?**
A: "We split 82,486 emails into 80% training (65,988) and 20% testing (16,498) sets. Logistic Regression learns patterns from training data. We validate on unseen test data to ensure real-world accuracy."

**Q: What about the real-time system?**
A: "The live detector loads the trained model and processes incoming emails instantly. Each email is logged with timestamp, classification, and alert severity—like an IDS (Intrusion Detection System)."

---

## 6. SYSTEM ADVANTAGES

✅ **High Accuracy**: 97.72% detection rate with minimal false positives
✅ **Real-Time Processing**: Sub-second classification per email
✅ **Audit Trail**: Complete logging for forensic analysis
✅ **Scalable**: Can process thousands of emails per hour
✅ **Interpretable**: ML model decisions can be explained
✅ **Cost-Effective**: Uses open-source libraries and algorithms
✅ **Deployed**: Fully functional with saved model artifacts

---

## 7. LIMITATIONS & FUTURE WORK

### Current Limitations:
- Simulated email stream (not connected to live mail server)
- Single ML model (no ensemble methods)
- Fixed feature size (3000 features)
- English language only

### Future Enhancements:
1. Integration with IMAP/SMTP for real live emails
2. Multi-model ensemble (Naive Bayes + SVM + Neural Networks)
3. Deep Learning (LSTM, BERT for semantic understanding)
4. Dynamic feature selection based on threat patterns
5. Multilingual support
6. Web dashboard with real-time alerts
7. Integration with mail servers (Gmail, Outlook API)
8. Feedback loop for continuous model improvement

---

**Document Version**: 1.0
**Date**: January 28, 2026
**Status**: Complete & FYP-Ready
