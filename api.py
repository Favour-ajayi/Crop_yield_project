from fastapi import FastAPI
import joblib
import pandas as pd

app = FastAPI()

# Load model
model = joblib.load("crop_yield_model.pkl")
features = joblib.load("model_features.pkl")

@app.get("/")
def home():
    return {"message": "Crop Yield Prediction API is running"}

@app.post("/predict")                                                                                                               
def predict(data: dict):

    df = pd.DataFrame([data])

    # Match training feature order
    df = df.reindex(columns=features, fill_value=0)

    prediction = model.predict(df)[0]

    return {
        "predicted_yield": float(prediction)
    }
