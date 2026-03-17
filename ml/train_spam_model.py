import joblib
import os
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.ensemble import RandomForestClassifier
from sklearn.pipeline import Pipeline

# ─── Synthetic Training Data ─────────────────────────────────────────────────
# Each tuple: (text, is_legitimate)
DATA = [
    # Legitimate (Civic Issues)
    ("Water leakage in sector 4 street 5", 1),
    ("Potholes on main road near bus stand", 1),
    ("Street light not working for 3 days", 1),
    ("Garbage dump overflowing and bad smell", 1),
    ("Power cut for 6 hours in our colony", 1),
    ("Emergency fire at the local market", 1),
    ("Water supply pipe burst near park", 1),
    ("Illegal parking blocking the footpath", 1),
    ("Traffic signal failed at intersection", 1),
    ("No water supply in sector 10", 1),
    ("Drainage blocked causing flooding", 1),
    ("Electricity wire hanging low dangerously", 1),
    ("Kachra gaadi nahi aayi hai", 1),
    ("Sadak pe gadha hai bahut bada", 1),
    ("Pani ki line toot gayi hai", 1),
    
    # Spam (Generic/Marketing/Gibberish)
    ("Buy cheap watches now at massive discounts", 0),
    ("Click here to win a free iphone 15 today!!!", 0),
    ("Work from home and earn 5000 daily no experience", 0),
    ("Meeting singles in your area fast and easy", 0),
    ("asdfghjkl qwerty uiop zxcvbnm", 0),
    ("Invest in crypto and double your money in a week", 0),
    ("Get high quality backlinks for your website", 0),
    ("Free trial for premium membership ending soon", 0),
    ("Hello how are you have a nice day", 0),
    ("Test complaint 123", 0),
    ("This is a random test message", 0),
    ("Limited time offer buy now and save", 0),
    ("Increase your followers on social media cheaply", 0),
    ("Cheap medicine available online no prescription", 0),
    ("Win a lottery prize of 1 million dollars", 0),
]

def train_model():
    texts = [item[0] for item in DATA]
    labels = [item[1] for item in DATA]
    
    # ─── ML Pipeline ─────────────────────────────────────────────────────────
    # We combine TF-IDF and Random Forest into a single Pipeline object
    # This ensures consistent preprocessing during inference.
    pipeline = Pipeline([
        ('tfidf', TfidfVectorizer(max_features=500, stop_words='english')),
        ('rf', RandomForestClassifier(n_estimators=50, random_state=42))
    ])
    
    # Train
    pipeline.fit(texts, labels)
    print("✅ Model trained successfully on synthetic data.")
    
    # ─── Save ────────────────────────────────────────────────────────────────
    # Save in the same directory as this script
    current_dir = os.path.dirname(os.path.abspath(__file__))
    model_path = os.path.join(current_dir, "spam_model.joblib")
    joblib.dump(pipeline, model_path)
    print(f"✅ Model saved to: {model_path}")

if __name__ == "__main__":
    train_model()
