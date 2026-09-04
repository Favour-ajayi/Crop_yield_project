from fastapi import FastAPI, Request
from fastapi.responses import PlainTextResponse
import joblib
import pandas as pd
# Import your function from ussd_app.py
from ussd_ngapp import ussd_handler 

app = FastAPI()

# Load model
model = joblib.load("crop_yield_model2.pkl")
features = joblib.load("model_features2.pkl")

@app.get("/")
def home():
    return {"message": "Crop Yield Prediction API is running"}

@app.post("/predict")                                          
def predict(data: dict):
    df = pd.DataFrame([data])
    df = df.reindex(columns=features, fill_value=0)
    prediction = model.predict(df)[0]
    return {"predicted_yield": float(prediction)}

# --- ADD THIS ROUTE FOR AFRICA'S TALKING ---
@app.post("/ussd")
async def ussd_endpoint(request: Request):
    # Africa's Talking sends data as form-urlencoded
    form_data = await request.form()
    # Convert to a standard dictionary to pass to your handler
    data_dict = dict(form_data)
    # Get the response string from your logic
    response_text = ussd_handler(data_dict)
    # Return as plain text because USSD requires simple strings
    return PlainTextResponse(response_text)