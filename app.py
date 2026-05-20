"""
app.py - Forest Fire Detection Flask App
Ensemble: CNN (MobileNetV3) + GradientBoosting + Master Hard Heuristics Gate
"""

import os, io, base64, numpy as np, pickle, torch, json
from datetime import datetime
from flask import Flask, request, jsonify, render_template
from PIL import Image
import timm
import torchvision.transforms as transforms

app = Flask(__name__)
DEVICE = torch.device("cpu")

# ── Load CNN ───────────────────────────────────────────────────────
cnn_model     = None
cnn_transform = None

try:
    with open("models/cnn_meta.pkl", "rb") as f:
        meta = pickle.load(f)
    model_name = meta.get("model_name", "mobilenetv3_small_075")
    img_size   = meta.get("img_size", 224)

    cnn_model = timm.create_model(model_name, pretrained=False, num_classes=2)
    cnn_model.load_state_dict(torch.load("models/cnn_fire_model.pth", map_location=DEVICE))
    cnn_model.eval()
    cnn_model.to(DEVICE)

    cnn_transform = transforms.Compose([
        transforms.Resize((img_size, img_size)),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
    ])
    print(f"✅ CNN loaded  →  {model_name}")
except Exception as e:
    print(f"⚠️ CNN load failed: {e}")

# ── Load Tabular Model ─────────────────────────────────────────────
tab_model  = None
tab_scaler = None

try:
    with open("models/tabular_bundle.pkl", "rb") as f:
        bundle = pickle.load(f)
    tab_model  = bundle["model"]
    tab_scaler = bundle["scaler"]
    print("✅ Tabular ML model bundle loaded successfully")
except Exception as e:
    print(f"⚠️ Tabular model load failed: {e}")

TABULAR_FEATURES = ["Temperature","RH","Ws","Rain","FFMC","DMC","DC","ISI","BUI","FWI"]
fire_events = []

# ── Master Hard Heuristics Override Check ────────────────────────────
def check_hard_heuristics(tabular_data):
    """
    Applies deterministic physical rules to prevent logical edge case failures.
    Returns (override_triggered, target_class, reasoning_string)
    """
    try:
        rain = float(tabular_data.get('Rain', 0.0))
        temp = float(tabular_data.get('Temperature', 0.0))
        ffmc = float(tabular_data.get('FFMC', 0.0))
        fwi  = float(tabular_data.get('FWI', 0.0))

        # Rule 1: Heavy rain physically extinguishes or prevents ignition spread
        if rain > 8.0:
            return True, 0, f"Override Triggered: High Rainfall ({rain}mm). Fire impossible."

        # Rule 2: Extreme cold temperature dampens ignition capabilities
        if temp < 12.0:
            return True, 0, f"Override Triggered: Temperature too cold ({temp}°C). Fire highly improbable."

        # Rule 3: Completely soaked fine fuels (low FFMC)
        if ffmc < 45.0:
            return True, 0, f"Override Triggered: Fuel moisture content too wet (FFMC={ffmc})."

        # Rule 4: Critically dangerous environment indices (Forces Fire true even if image looks clear)
        if fwi > 25.0 and temp > 38.0 and rain == 0:
            return True, 1, f"Override Triggered: Extreme Weather Danger Index (FWI={fwi}). Fire highly probable."

    except Exception as e:
        print(f"Error checking heuristics: {e}")
    
    return False, None, ""

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/predict_ensemble', methods=['POST'])
def predict_ensemble():
    try:
        # 1. Parse Image File
        if 'image' not in request.files:
            return jsonify({"success": False, "error": "No image part"}), 400
        file = request.files['image']
        if file.filename == '':
            return jsonify({"success": False, "error": "No selected file"}), 400

        img_bytes = file.read()
        img_pil = Image.open(io.BytesIO(img_bytes)).convert("RGB")

        # 2. Parse Tabular Metadata Inputs
        input_tabular_dict = {}
        for f in TABULAR_FEATURES:
            val = request.form.get(f, "0")
            input_tabular_dict[f] = float(val.strip())

        lat = request.form.get("lat", "")
        lng = request.form.get("lng", "")

        # ── EXPLICIT HEURISTIC STEP (The Hard Gatekeeper) ──
        override_triggered, target_class, reasoning = check_hard_heuristics(input_tabular_dict)

        buf = io.BytesIO()
        img_pil.resize((300, 200)).save(buf, format="JPEG", quality=85)
        img_b64 = base64.b64encode(buf.getvalue()).decode()

        if override_triggered:
            final_label = "✅ NO FIRE" if target_class == 0 else "🔥 FIRE DETECTED"
            return jsonify({
                "success":    True,
                "label":      f"{final_label} ({reasoning})",
                "class":      int(target_class),
                "confidence": 100,
                "thumbnail":  f"data:image/jpeg;base64,{img_b64}",
                "lat":        lat,
                "lng":        lng,
                "votes": [
                    {"source": "Master Hard Heuristics Gatekeeper", "fire": int(target_class), "conf": 100.0, "weight": 999.0}
                ]
            })

        # 3. Model Predictors Run ONLY if Heuristics Clear the Inputs
        votes = []
        
        # Run Vision Model Prediction
        if cnn_model and cnn_transform:
            tensor = cnn_transform(img_pil).unsqueeze(0).to(DEVICE)
            with torch.no_grad():
                logits = cnn_model(tensor)
                probs  = torch.softmax(logits, dim=1)[0]
            cnn_fire_prob = float(probs[1])
            votes.append((1 if cnn_fire_prob > 0.5 else 0, cnn_fire_prob if cnn_fire_prob > 0.5 else (1 - cnn_fire_prob), "CNN Vision Model", 0.55))
        
        # Run Tabular ML Model Prediction
        if tab_model and tab_scaler:
            features_array = np.array([[input_tabular_dict[f] for f in TABULAR_FEATURES]])
            features_scaled = tab_scaler.transform(features_array)
            tab_prob = float(tab_model.predict_proba(features_scaled)[0][1])
            votes.append((1 if tab_prob > 0.5 else 0, tab_prob if tab_prob > 0.5 else (1 - tab_prob), "Tabular ML Engine", 0.45))

        # 4. Standard Weighted Assembly
        total_weight = sum(v[3] for v in votes)
        fire_weight  = sum(v[3] for v in votes if v[0] == 1)
        
        final_is_fire = (fire_weight / total_weight) >= 0.5
        confidence    = int((fire_weight / total_weight) * 100) if final_is_fire else int((1 - (fire_weight / total_weight)) * 100)

        label = "✅ NO FIRE" if not final_is_fire else "🔥 FIRE DETECTED"

        # Log active burning tracking marks
        if final_is_fire and confidence > 65:
            fire_events.append({
                "lat":        float(lat) if lat else 18.52,
                "lng":        float(lng) if lng else 73.85,
                "confidence": confidence,
                "time":       datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            })
            if len(fire_events) > 50:
                fire_events.pop(0)

        return jsonify({
            "success":    True,
            "label":      label,
            "class":      int(final_is_fire),
            "confidence": confidence,
            "thumbnail":  f"data:image/jpeg;base64,{img_b64}",
            "lat":        lat,
            "lng":        lng,
            "votes": [
                {"source": s, "fire": f, "conf": round(c * 100, 1), "weight": w}
                for f, c, s, w in votes
            ]
        })

    except Exception as e:
        import traceback; traceback.print_exc()
        return jsonify({"success": False, "error": str(e)}), 500

@app.route('/get_fire_events', methods=['GET'])
def get_fire_events():
    return jsonify({"success": True, "events": fire_events})

if __name__ == '__main__':
    app.run(debug=True, port=5000)