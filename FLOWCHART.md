# System Flowchart & Process Flow Documentation
## Real-Time Email Phishing Detection System

---

## FLOWCHART 1: TRAINING PIPELINE (Offline)

```
START
  │
  ▼
┌──────────────────────────┐
│ Load Phishing Email      │
│ Dataset (CSV)            │
│ 82,486 emails            │
└────────────┬─────────────┘
             │
             ▼
┌──────────────────────────┐
│ Preprocess All Emails    │
│ - Lowercase              │
│ - Remove URLs            │
│ - Remove special chars   │
│ - Tokenize               │
│ - Remove stopwords       │
└────────────┬─────────────┘
             │
             ▼
┌──────────────────────────┐
│ Generate TF-IDF Features │
│ Output: 82486 × 3000     │
│ Sparse matrix            │
└────────────┬─────────────┘
             │
             ▼
┌──────────────────────────┐
│ Split Data               │
│ Train: 65,988 (80%)      │
│ Test: 16,498 (20%)       │
│ Stratified split         │
└────────────┬─────────────┘
             │
             ▼
┌──────────────────────────┐
│ Train Logistic           │
│ Regression Model         │
│ Learn patterns from      │
│ training data            │
└────────────┬─────────────┘
             │
             ▼
┌──────────────────────────┐
│ Evaluate on Test Set     │
│ Calculate metrics:       │
│ - Accuracy               │
│ - Precision              │
│ - Recall                 │
│ - F1-Score               │
└────────────┬─────────────┘
             │
             ▼
┌──────────────────────────┐
│ Generate Confusion       │
│ Matrix Heatmap           │
│ Visualize results        │
└────────────┬─────────────┘
             │
             ▼
┌──────────────────────────┐
│ Save Model & Vectorizer  │
│ - phishing_model.pkl     │
│ - tfidf_vectorizer.pkl   │
└────────────┬─────────────┘
             │
             ▼
            END
      (Training Complete)
```

---

## FLOWCHART 2: REAL-TIME DETECTION PIPELINE (Online)

```
START
  │
  ▼
┌──────────────────────────┐
│ Initialize System        │
│ Load trained model       │
│ Load TF-IDF vectorizer   │
│ Initialize log file      │
└────────────┬─────────────┘
             │
             ▼
┌──────────────────────────┐
│ Display: "IDS Started"   │
│ 🔴 Live Detection Mode   │
└────────────┬─────────────┘
             │
             ▼
       ┌─────────────────┐
       │ Email Queue     │
       │ (Email Stream)  │
       └────────┬────────┘
                │
                ▼
       ┌──────────────────────────┐
       │ Receive Next Email       │
       │ (from stream)            │
       └────────┬─────────────────┘
                │
                ▼
       ┌──────────────────────────┐
       │ Preprocess Email         │
       │ - Extract text           │
       │ - Lowercase              │
       │ - Remove URLs            │
       │ - Remove special chars   │
       │ - Tokenize               │
       │ - Remove stopwords       │
       └────────┬─────────────────┘
                │
                ▼
       ┌──────────────────────────┐
       │ Vectorize Text           │
       │ Convert to TF-IDF        │
       │ (3000 features)          │
       └────────┬─────────────────┘
                │
                ▼
       ┌──────────────────────────┐
       │ Run ML Classifier        │
       │ Logistic Regression      │
       │ prediction = model(vec)  │
       └────────┬─────────────────┘
                │
        ┌───────┴────────┐
        │                │
        ▼                ▼
   ┌─────────┐      ┌──────────┐
   │Phishing │      │Legitimate│
   │(pred=1) │      │ (pred=0) │
   └────┬────┘      └────┬─────┘
        │                │
        ▼                ▼
   ┌─────────┐      ┌──────────┐
   │Alert:   │      │Alert:    │
   │HIGH     │      │LOW       │
   │Status:  │      │Status:   │
   │PHISHING │      │LEGIT.    │
   └────┬────┘      └────┬─────┘
        │                │
        └────────┬───────┘
                 │
                 ▼
    ┌─────────────────────────┐
    │ Write to Log File       │
    │ logs/alerts.log         │
    │                         │
    │ Format:                 │
    │ Timestamp | Status |    │
    │ Alert | Email           │
    └────────┬────────────────┘
             │
             ▼
    ┌─────────────────────────┐
    │ Print to Console        │
    │ [TIMESTAMP] Alert Type  │
    │ 📧 Email Content        │
    └────────┬────────────────┘
             │
             ▼
    ┌─────────────────────────┐
    │ Wait 1 Second           │
    │ (Simulate Processing)   │
    └────────┬────────────────┘
             │
             ▼
    ┌─────────────────────────┐
    │ More Emails in Stream?  │
    │                         │
    │ YES ──→ Go to           │
    │          "Receive Email"│
    │                         │
    │ NO ──→ Continue below   │
    └────────┬────────────────┘
             │
             ▼
    ┌─────────────────────────┐
    │ All Emails Processed    │
    │ Display Summary         │
    │ Alerts logged           │
    └────────┬────────────────┘
             │
             ▼
            END
      (Detection Complete)
```

---

## FLOWCHART 3: ALERT LOGGING PROCESS (Detail)

```
Input: Prediction Result
       │
       ▼
┌──────────────────┐
│ Get Timestamp    │
│ YYYY-MM-DD       │
│ HH:MM:SS         │
└────────┬─────────┘
         │
         ▼
┌──────────────────────────┐
│ Determine Classification │
│                          │
│ If pred == 1:            │
│  - Status: "PHISHING"    │
│  - Alert: "HIGH"         │
│                          │
│ Else:                    │
│  - Status: "LEGITIMATE"  │
│  - Alert: "LOW"          │
└────────┬─────────────────┘
         │
         ▼
┌──────────────────────────┐
│ Format Log Entry         │
│                          │
│ "{timestamp} | {status}  │
│  | Alert:{level} |       │
│  {email_text}"           │
└────────┬─────────────────┘
         │
         ▼
┌──────────────────────────┐
│ Append to File           │
│ logs/alerts.log          │
│ (append mode, UTF-8)     │
└────────┬─────────────────┘
         │
         ▼
       Output: Log Line Added
```

---

## PROCESS FLOW: EMAIL TEXT → PREDICTION

**Example**: 
Input Email: "Dear user, your account has been suspended. Click the link to verify. http://fake-site.com"

```
STEP 1: ORIGINAL TEXT
┌─────────────────────────────────────────────────┐
│ Dear user, your account has been suspended.     │
│ Click the link to verify. http://fake-site.com  │
└─────────────────────────────────────────────────┘

STEP 2: LOWERCASE
┌─────────────────────────────────────────────────┐
│ dear user, your account has been suspended.     │
│ click the link to verify. http://fake-site.com  │
└─────────────────────────────────────────────────┘

STEP 3: REMOVE URLs
┌─────────────────────────────────────────────────┐
│ dear user, your account has been suspended.     │
│ click the link to verify.                       │
└─────────────────────────────────────────────────┘

STEP 4: REMOVE SPECIAL CHARACTERS
┌─────────────────────────────────────────────────┐
│ dear user your account has been suspended click │
│ the link to verify                              │
└─────────────────────────────────────────────────┘

STEP 5: TOKENIZATION
┌─────────────────────────────────────────────────┐
│ ['dear', 'user', 'your', 'account', 'has',      │
│  'been', 'suspended', 'click', 'the', 'link',   │
│  'to', 'verify']                                │
└─────────────────────────────────────────────────┘

STEP 6: REMOVE STOPWORDS (the, to, has, been, etc.)
┌─────────────────────────────────────────────────┐
│ ['dear', 'user', 'your', 'account', 'suspended',│
│  'click', 'link', 'verify']                     │
└─────────────────────────────────────────────────┘

STEP 7: TF-IDF VECTORIZATION
┌─────────────────────────────────────────────────┐
│ [0, 0.25, 0.35, 0.18, 0.42, 0, ..., 0.31]      │
│ (3000-dimensional vector)                       │
└─────────────────────────────────────────────────┘

STEP 8: ML CLASSIFICATION
┌─────────────────────────────────────────────────┐
│ Input vector → Logistic Regression              │
│ Compute probability scores                      │
│ P(Phishing) = 0.94, P(Legitimate) = 0.06       │
│ Prediction = 1 (PHISHING)                       │
└─────────────────────────────────────────────────┘

STEP 9: OUTPUT & LOGGING
┌─────────────────────────────────────────────────┐
│ [2026-01-28 20:18:51] ⚠️ PHISHING DETECTED     │
│                                                 │
│ Log Entry:                                      │
│ 2026-01-28 20:18:51 | PHISHING | Alert:HIGH |  │
│ Dear user, your account has been suspended...  │
└─────────────────────────────────────────────────┘
```

---

## SYSTEM STATE TRANSITIONS

```
┌─────────────────────────────┐
│   SYSTEM STATES             │
└─────────────────────────────┘

     IDLE STATE
         │
         │ (Start signal)
         ▼
   ┌─────────────┐
   │  LOADING    │
   │  Models &   │
   │  Vectorizer │
   └──────┬──────┘
          │ (Models loaded)
          ▼
   ┌──────────────────┐
   │  LISTENING       │
   │  FOR EMAILS      │
   └──────┬───────────┘
          │ (Email received)
          ▼
   ┌──────────────────┐
   │  PROCESSING      │
   │  - Preprocess    │
   │  - Vectorize     │
   │  - Classify      │
   └──────┬───────────┘
          │ (Classification done)
          ▼
   ┌──────────────────┐
   │  LOGGING         │
   │  Alert recorded  │
   └──────┬───────────┘
          │ (Log entry written)
          ▼
   ┌──────────────────┐
   │  WAITING         │
   │  For next email  │
   └──────┬───────────┘
          │
    ┌─────┴─────────────────────┐
    │                           │
    │ (Email) ──→ PROCESSING    │
    │                           │
    │ (System Stop) ──→ IDLE    │
    └──────────────────────────┘
```

---

## PERFORMANCE MONITORING FLOW

```
┌──────────────────────────────┐
│ Model Evaluation Metrics     │
└──────────────┬───────────────┘
               │
        ┌──────┴─────────────────────┐
        │                            │
        ▼                            ▼
   ┌─────────────┐            ┌──────────────┐
   │ ACCURACY    │            │ PRECISION    │
   │   97.72%    │            │   98% (both) │
   │             │            │              │
   │ Overall     │            │ False Pos.   │
   │ correctness │            │ Rate LOW     │
   └─────────────┘            └──────────────┘
        │                            │
        └──────────┬─────────────────┘
                   │
                   ▼
        ┌──────────────────┐
        │ Model Fitness:   │
        │     EXCELLENT    │
        │                  │
        │ Ready for        │
        │ Production ✅    │
        └──────────────────┘
```

---

**Document Version**: 1.0
**Date**: January 28, 2026
**Status**: Complete & Viva-Ready
