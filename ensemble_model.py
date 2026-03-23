"""
Ensemble Model Training and Prediction
Combines multiple ML models for better phishing detection accuracy
"""
import joblib
import numpy as np
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier, VotingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix
from config import Config
from logger import setup_logger

logger = setup_logger("phishing_detection.ensemble")

class EnsembleModel:
    """Ensemble classifier combining multiple models"""
    
    def __init__(self, load_existing=True):
        self.vectorizer = None
        self.ensemble_model = None
        self.individual_models = {}
        
        if load_existing:
            self.load_models()
    
    def load_models(self):
        """Load pre-trained ensemble models"""
        try:
            self.ensemble_model = joblib.load("ensemble_model.pkl")
            self.vectorizer = joblib.load("tfidf_vectorizer.pkl")
            logger.info("Ensemble models loaded successfully")
        except FileNotFoundError:
            logger.warning("Ensemble models not found - will train new models")
            self.ensemble_model = None
    
    def train(self, X_train, X_test, y_train, y_test):
        """
        Train ensemble model with multiple classifiers
        
        Args:
            X_train: Training features
            X_test: Testing features
            y_train: Training labels
            y_test: Testing labels
            
        Returns:
            dict: Training results and metrics
        """
        logger.info("Training ensemble model with multiple classifiers...")
        
        # Model 1: Logistic Regression
        lr = LogisticRegression(max_iter=1000, random_state=42)
        lr.fit(X_train, y_train)
        lr_pred = lr.predict(X_test)
        lr_acc = accuracy_score(y_test, lr_pred)
        self.individual_models['logistic_regression'] = {
            'model': lr,
            'accuracy': lr_acc,
            'predictions': lr_pred
        }
        logger.info(f"Logistic Regression - Accuracy: {lr_acc:.4f}")
        
        # Model 2: Random Forest
        rf = RandomForestClassifier(n_estimators=100, max_depth=15, random_state=42, n_jobs=-1)
        rf.fit(X_train, y_train)
        rf_pred = rf.predict(X_test)
        rf_acc = accuracy_score(y_test, rf_pred)
        self.individual_models['random_forest'] = {
            'model': rf,
            'accuracy': rf_acc,
            'predictions': rf_pred
        }
        logger.info(f"Random Forest - Accuracy: {rf_acc:.4f}")
        
        # Model 3: Gradient Boosting
        gb = GradientBoostingClassifier(n_estimators=100, learning_rate=0.1, random_state=42)
        gb.fit(X_train, y_train)
        gb_pred = gb.predict(X_test)
        gb_acc = accuracy_score(y_test, gb_pred)
        self.individual_models['gradient_boosting'] = {
            'model': gb,
            'accuracy': gb_acc,
            'predictions': gb_pred
        }
        logger.info(f"Gradient Boosting - Accuracy: {gb_acc:.4f}")
        
        # Ensemble: Voting Classifier
        self.ensemble_model = VotingClassifier(
            estimators=[
                ('lr', lr),
                ('rf', rf),
                ('gb', gb)
            ],
            voting='soft'  # Use probability estimates
        )
        self.ensemble_model.fit(X_train, y_train)
        ensemble_pred = self.ensemble_model.predict(X_test)
        ensemble_acc = accuracy_score(y_test, ensemble_pred)
        logger.info(f"Ensemble Model - Accuracy: {ensemble_acc:.4f}")
        
        # Calculate metrics
        results = {
            'ensemble_accuracy': ensemble_acc,
            'ensemble_precision': precision_score(y_test, ensemble_pred),
            'ensemble_recall': recall_score(y_test, ensemble_pred),
            'ensemble_f1': f1_score(y_test, ensemble_pred),
            'confusion_matrix': confusion_matrix(y_test, ensemble_pred).tolist(),
            'individual_models': {
                'logistic_regression': lr_acc,
                'random_forest': rf_acc,
                'gradient_boosting': gb_acc
            }
        }
        
        return results
    
    def predict_with_confidence(self, features):
        """
        Predict with confidence scores from all models
        
        Args:
            features: Feature vector
            
        Returns:
            dict: Prediction with confidence from each model
        """
        if self.ensemble_model is None:
            raise ValueError("Model not trained or loaded")
        
        # Ensemble prediction
        prediction = self.ensemble_model.predict(features)[0]
        probabilities = self.ensemble_model.predict_proba(features)[0]
        
        # Get predictions from individual models
        individual_predictions = {}
        for name, model_info in self.individual_models.items():
            model = model_info['model']
            pred = model.predict(features)[0]
            prob = model.predict_proba(features)[0]
            individual_predictions[name] = {
                'prediction': int(pred),
                'probability': float(prob[1])  # Probability of phishing
            }
        
        return {
            'ensemble_prediction': int(prediction),
            'ensemble_confidence': float(probabilities[prediction] * 100),
            'individual_models': individual_predictions,
            'phishing_probability': float(probabilities[1] * 100)
        }
    
    def save_models(self):
        """Save trained models to disk"""
        try:
            if self.ensemble_model:
                joblib.dump(self.ensemble_model, "ensemble_model.pkl")
                logger.info("Ensemble model saved")
            
            # Also save individual models
            joblib.dump(self.individual_models, "individual_models.pkl")
            logger.info("Individual models saved")
        except Exception as e:
            logger.error(f"Error saving models: {str(e)}")


class EnsemblePredictor:
    """Wrapper for prediction with fallbacks"""
    
    def __init__(self):
        self.ensemble = EnsembleModel()
        self.logistic_regression = None
        self.load_fallback_model()
    
    def load_fallback_model(self):
        """Load fallback logistic regression model"""
        try:
            self.logistic_regression = joblib.load(Config.MODEL_PATH)
        except:
            logger.warning("Fallback model not available")
    
    def predict(self, features, use_ensemble=True):
        """
        Predict with automatic fallback
        
        Args:
            features: Feature vector
            use_ensemble: Try ensemble first if True
            
        Returns:
            dict: Prediction result
        """
        try:
            if use_ensemble and self.ensemble.ensemble_model:
                return self.ensemble.predict_with_confidence(features)
        except Exception as e:
            logger.warning(f"Ensemble prediction failed: {str(e)}")
        
        # Fallback to logistic regression
        if self.logistic_regression:
            prediction = self.logistic_regression.predict(features)[0]
            probabilities = self.logistic_regression.predict_proba(features)[0]
            
            return {
                'prediction': int(prediction),
                'confidence': float(probabilities[prediction] * 100),
                'source': 'logistic_regression_fallback'
            }
        
        raise ValueError("No prediction model available")


# Global predictor instance
ensemble_predictor = EnsemblePredictor()
