import numpy as np
from PIL import Image
import tensorflow as tf

# Load trained model
model = tf.keras.models.load_model("crop_model.h5")

# Class labels (auto from training)
CLASS_NAMES = ['cotton', 'jowar', 'rice', 'sugarcane', 'wheat']

def preprocess_image(uploaded_file):
    img = Image.open(uploaded_file).convert("RGB")
    img = img.resize((224, 224))
    img = np.array(img) / 255.0
    img = np.expand_dims(img, axis=0)
    return img

def predict_from_photo(uploaded_file, lat=None, lon=None):

    img = preprocess_image(uploaded_file)

    preds = model.predict(img)[0]
    idx = np.argmax(preds)

    crop = CLASS_NAMES[idx]
    confidence = float(preds[idx] * 100)

    return {
        "crop": crop.capitalize(),
        "health_pct": int(confidence),
        "health_label": "Good" if confidence > 70 else "Moderate",
        "disease": "Unknown",
        "stage": "Vegetative",
        "season": "Kharif",
        "confidence": round(confidence, 2),
        "observation": f"Detected {crop} using trained ML model",
        "watering": "Standard irrigation",
        "fertilizer": "Use NPK based on soil test",
        "pest_alert": "Monitor regularly",
        "days_remaining": 60,
        "zones": "Maharashtra"
    }