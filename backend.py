from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import base64
import io
from pathlib import Path
import sys
from PIL import Image
import json
from src.model_utils import predict_from_photo, train_model
import threading

sys.path.insert(0, str(Path(__file__).resolve().parent / "backend"))

from routers.auth import router as auth_router
from routers.analysis import router as analysis_router

app = FastAPI(title="GeoCrop ML Backend", description="Backend for crop identification and retraining")
app.include_router(auth_router, prefix="/auth")
app.include_router(analysis_router, prefix="/analysis")

class PredictRequest(BaseModel):
    image_base64: str
    lat: float = 19.9975
    lon: float = 74.7381
    language: str = "en"

class RetrainResponse(BaseModel):
    status: str
    message: str

@app.post("/predict")
async def predict_crop(request: PredictRequest):
    try:
        # Decode base64 image
        image_data = base64.b64decode(request.image_base64)
        image = Image.open(io.BytesIO(image_data))

        # Run prediction
        result = predict_from_photo(image)

        # Add location for geo fusion if needed
        result["lat"] = request.lat
        result["lon"] = request.lon
        result["language"] = request.language

        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Prediction failed: {str(e)}")

@app.post("/retrain")
async def retrain_model():
    try:
        # Run retraining in background thread to avoid blocking
        def train():
            print("Starting model retraining...")
            train_model()
            print("Model retraining completed.")

        thread = threading.Thread(target=train)
        thread.start()

        return RetrainResponse(
            status="started",
            message="Model retraining started in background. Check logs for progress."
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Retraining failed: {str(e)}")

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)