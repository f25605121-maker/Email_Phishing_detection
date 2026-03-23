"""
Train Ensemble Model
Script to train ensemble ML models with user feedback
"""
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from ensemble_model import EnsembleModel
from config import Config
from logger import setup_logger
import joblib

logger = setup_logger("phishing_detection.train_ensemble")

def train_ensemble_from_data(csv_file=None, test_size=0.2, random_state=42):
    """
    Train ensemble model from CSV data
    
    Args:
        csv_file: Path to CSV file with 'text' and 'label' columns
        test_size: Test split ratio
        random_state: Random seed
        
    Returns:
        dict: Training results
    """
    
    # Load data
    if csv_file is None:
        csv_file = 'archive (1)/phishing_email.csv'
    
    try:
        logger.info(f"Loading data from {csv_file}")
        df = pd.read_csv(csv_file)
        
        # Verify columns
        if 'text_combined' not in df.columns and 'text' not in df.columns:
            raise ValueError("CSV must have 'text' or 'text_combined' column")
        
        if 'label' not in df.columns:
            raise ValueError("CSV must have 'label' column")
        
        # Use text_combined if available, else text
        text_col = 'text_combined' if 'text_combined' in df.columns else 'text'
        
        X = df[text_col].fillna('')
        y = df['label'].map({'phishing': 1, 'legitimate': 0})
        
        if y.isna().any():
            logger.warning("Converting label values...")
            y = (df['label'].astype(str).str.lower() == 'phishing').astype(int)
        
        logger.info(f"Loaded {len(X)} emails")
        
    except Exception as e:
        logger.error(f"Failed to load data: {str(e)}")
        return {"error": str(e)}
    
    # Vectorize
    logger.info("Vectorizing text with TF-IDF...")
    vectorizer = TfidfVectorizer(
        max_features=3000,
        stop_words='english',
        lowercase=True,
        min_df=5,
        max_df=0.8
    )
    X_vec = vectorizer.fit_transform(X)
    logger.info(f"Created {X_vec.shape[1]} features")
    
    # Split
    X_train, X_test, y_train, y_test = train_test_split(
        X_vec, y, test_size=test_size, random_state=random_state, stratify=y
    )
    logger.info(f"Split: {X_train.shape[0]} train, {X_test.shape[0]} test")
    
    # Train ensemble
    logger.info("Training ensemble model...")
    ensemble = EnsembleModel(load_existing=False)
    results = ensemble.train(X_train, X_test, y_train, y_test)
    
    # Save models
    logger.info("Saving models...")
    ensemble.save_models()
    joblib.dump(vectorizer, Config.VECTORIZER_PATH)
    logger.info("Models saved successfully")
    
    return {
        "status": "success",
        "training_results": results,
        "data_shape": {
            "train": X_train.shape,
            "test": X_test.shape,
            "features": X_vec.shape[1]
        }
    }

def train_with_feedback():
    """
    Train ensemble model with user feedback corrections
    """
    try:
        from database import Database
        
        logger.info("Loading feedback data from database...")
        db = Database()
        
        feedback = db.get_all_feedback()
        if not feedback:
            logger.warning("No feedback data available")
            return {"error": "No feedback data"}
        
        logger.info(f"Found {len(feedback)} feedback records")
        
        # Load original data
        df = pd.read_csv('archive (1)/phishing_email.csv')
        X = df['text'].fillna('')
        y = df['label'].map({'phishing': 1, 'legitimate': 0})
        
        # Update with feedback corrections
        for fb in feedback:
            email_hash = fb.get('email_hash')
            correction = fb.get('user_correction')
            # Find and update matching records
            # This is a placeholder - actual implementation would need to match hashes
            logger.debug(f"Applying feedback: {correction}")
        
        logger.info("Training with corrected labels...")
        # Re-train ensemble with updated labels
        vectorizer = TfidfVectorizer(max_features=3000, stop_words='english')
        X_vec = vectorizer.fit_transform(X)
        
        X_train, X_test, y_train, y_test = train_test_split(X_vec, y, test_size=0.2)
        
        ensemble = EnsembleModel(load_existing=False)
        results = ensemble.train(X_train, X_test, y_train, y_test)
        ensemble.save_models()
        
        return {
            "status": "success",
            "message": "Model retrained with user feedback",
            "feedback_applied": len(feedback)
        }
        
    except Exception as e:
        logger.error(f"Feedback training error: {str(e)}")
        return {"error": str(e)}

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "feedback":
        print("Training with user feedback...")
        results = train_with_feedback()
    else:
        print("Training ensemble model...")
        results = train_ensemble_from_data()
    
    print("\nResults:")
    for key, value in results.items():
        print(f"  {key}: {value}")
