from supabase import create_client
import requests
from datetime import datetime
import joblib
import pandas as pd


# --- CONFIGURATION ---
import os
import tomllib

def load_supabase_creds():
    # On a host, use environment variables; locally, read secrets.toml
    url = os.environ.get("SUPABASE_URL")
    key = os.environ.get("SUPABASE_KEY")
    if url and key:
        return url, key
    with open(".streamlit/secrets.toml", "rb") as f:
        s = tomllib.load(f)["supabase"]
    return s["url"], s["key"]

SUPABASE_URL, SUPABASE_KEY = load_supabase_creds()
supabase = create_client(SUPABASE_URL, SUPABASE_KEY)

#Load model directly
model = joblib.load("crop_yield_model2.pkl")
features = joblib.load("model_features2.pkl")

def ussd_handler(request_data):
    # 1. Capture incoming data correctly from FastAPI
    text = request_data.get("text", "")
    phone_number = request_data.get("phoneNumber", "") 
    
    levels = text.split('*')
    response = ""

    # 2. Farmer Logic
    saved_name = None
    try:
        user_check = supabase.table("Users_NG")\
        .select("name")\
        .eq("Phone_number", phone_number)\
        .limit(1)\
        .execute()
        if user_check.data:
            saved_name = user_check.data[0]['name']
    except Exception:
        saved_name = None  # continue even if DB lookup fail

    # 3. Menu Logic
    if text == "":
        greeting = f"Welcome, {saved_name}" if saved_name else "Welcome to SmartFarm NG"
        response = f"CON {greeting}\n1. Predict Yield\n2. View Last Prediction"

    elif text == "1":
        response = "CON Select Crop:\n1. Rice\n2. Maize\n3. Cassava"

    elif len(levels) == 2 and levels[0] == "1":
        response = "CON Select Season:\n1. Wet\n2. Dry\n3. Annual"

    elif len(levels) == 3 and levels[0] == "1":
        response = "CON Enter State (e.g. Kano):"

    elif len(levels) == 4 and levels[0] == "1":
        response = "CON Enter Area (Hectares):"

    elif len(levels) == 5 and levels[0] == "1":
        try:
            crop_map = {"1": "Rice", "2": "Maize", "3": "Cassava"}
            season_map = {"1": "Wet", "2": "Dry", "3": "Annual"}
            
            crop = crop_map.get(levels[1], "Rice")
            season = season_map.get(levels[2], "Wet")
            state = levels[3].strip().title()   
            area = float(levels[4])

            # Call your internal prediction API
            # Call your internal prediction API
            all_states = [
                "Abia", "Adamawa", "Akwa Ibom", "Anambra", "Bauchi", "Bayelsa",
                "Benue", "Borno", "Cross River", "Delta", "Ebonyi", "Edo", "Ekiti",
                "Enugu", "FCT - Abuja", "Gombe", "Imo", "Jigawa", "Kaduna", "Kano",
                "Katsina", "Kebbi", "Kogi", "Kwara", "Lagos", "Nasarawa", "Niger",
                "Ogun", "Ondo", "Osun", "Oyo", "Plateau", "Rivers", "Sokoto",
                "Taraba", "Yobe", "Zamfara"
            ]
            all_crops   = ["Rice", "Maize", "Cassava"]
            all_seasons = ["Wet", "Dry", "Annual"]

            api_payload = {
            "Planting_Year": 2026,
            "Planting_Month": 5,
            "Area": area,
            }
            for c in all_crops:
                api_payload[f"Crop_{c}"] = 1 if crop == c else 0
            for s in all_seasons:
                api_payload[f"Season_{s}"] = 1 if season == s else 0
            for st in all_states:
                api_payload[f"State_{st}"] = 1 if state == st else 0

            df = pd.DataFrame([api_payload])
            df = df.reindex(columns=features, fill_value=0)
            yield_val = float(model.predict(df)[0])

           # api_res = requests.post("http://127.0.0.1:8001/predict", json=api_payload, timeout=15)
           #yield_val = api_res.json()['predicted_yield']

            total_tons = yield_val * area
            total_kg = total_tons * 1000
            total_bags = total_kg / 50
            response = f"END Hi {saved_name or ''},\nYield: {yield_val:.2f} Tons/Ha\nTotal: {total_tons:.2f} Tons\n={total_kg:,.0f}kg / {total_bags:,.0f} bags(50kg)"

            # Save to Supabase
            supabase.table("Predictions_NG").insert({
                "name": saved_name or "USSD Farmer",
                "Crop": crop,
                "State": state,
                "Season": season,
                "Area": area,
                "Predicted_yield": float(yield_val),
                "Date_recorded": datetime.now().isoformat()
            }).execute()

        except Exception as e:
            print(f"USSD ERROR: {e}") 
            response = f"END Error: {str(e)}" 

            #response = "END Error: System busy, try again."

    elif text == "2":
        try:
            hist = supabase.table("Predictions_NG").select("*").eq("name", saved_name).order("Date_recorded", desc=True).limit(1).execute()
            if hist.data:
                res = hist.data[0]
                response = f"END Last: {res['Crop']}\nYield: {round(res.get('Predicted_yield', 0), 2)} Tons/Ha"
            else:
                response = "END No history found."
        except Exception:
            response = "END Could not fetch history."

    return response