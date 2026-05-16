import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score
import joblib
import os
import numpy as np

MODEL_PATH = 'data/crop_rf_model.pkl'

def train_model():
    """Trains Random Forest on synthetic multispectral data (demo)."""
    print("Generating synthetic training data and training model...")
    np.random.seed(42)
    n_samples = 600
    data = {
        'B2': np.random.uniform(100, 800, n_samples),   # Blue
        'B3': np.random.uniform(200, 1200, n_samples),  # Green
        'B4': np.random.uniform(100, 1500, n_samples),  # Red
        'B8': np.random.uniform(800, 4000, n_samples),  # NIR
    }
    ndvi_mock = (data['B8'] - data['B4']) / (data['B8'] + data['B4'] + 1e-8)
    crop_type = np.where(ndvi_mock > 0.6, 1, np.where(ndvi_mock > 0.3, 2, 0))  # 1=Sugarcane, 2=Cotton, 0=Fallow

    df = pd.DataFrame(data)
    df['CropType'] = crop_type

    X = df[['B2', 'B3', 'B4', 'B8']]
    y = df['CropType']

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.25, random_state=42)
    clf = RandomForestClassifier(n_estimators=100, random_state=42)
    clf.fit(X_train, y_train)

    accuracy = accuracy_score(y_test, clf.predict(X_test))
    print(f"✅ Model trained with accuracy: {accuracy:.2f}")

    os.makedirs('data', exist_ok=True)
    joblib.dump(clf, MODEL_PATH)
    return clf

def load_and_predict(features_df):
    """Loads model (auto-trains if missing) and predicts."""
    if not os.path.exists(MODEL_PATH):
        train_model()
    clf = joblib.load(MODEL_PATH)
    return clf.predict(features_df)