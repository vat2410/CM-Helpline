import joblib
import os
import logging

logger = logging.getLogger(__name__)

# Cache the model in memory
_MODEL = None

def load_spam_model():
    global _MODEL
    try:
        model_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "ml", "spam_model.joblib")
        if os.path.exists(model_path):
            _MODEL = joblib.load(model_path)
            logger.info("✅ ML Spam Model loaded successfully.")
        else:
            logger.warning("⚠️ ML Spam Model file not found. Run 'python ml/train_spam_model.py' first.")
    except Exception as e:
        logger.error(f"❌ Error loading ML Spam Model: {e}")

def predict_legitimacy(text: str) -> dict:
    """
    Predicts if a complaint is legitimate (1) or spam (0).
    Returns: { "is_legitimate": bool, "spam_score": float }
    """
    global _MODEL
    # Fallback to legitimate if model not loaded
    if _MODEL is None:
        return {"is_legitimate": True, "spam_score": 0.0}
    
    try:
        # Pipeline handles TF-IDF and RF prediction
        prediction = _MODEL.predict([text])[0]
        prob = _MODEL.predict_proba([text])[0]
        
        # In our model: 1 = Legitimate, 0 = Spam
        # prob[1] is confidence for Legitimate
        # prob[0] is confidence for Spam
        is_legit = bool(prediction == 1)
        score = float(prob[0]) # Spam score is probability of being spam
        
        return {
            "is_legitimate": is_legit,
            "spam_score": round(score, 4)
        }
    except Exception as e:
        logger.error(f"❌ ML prediction error: {e}")
        return {"is_legitimate": True, "spam_score": 0.0}
