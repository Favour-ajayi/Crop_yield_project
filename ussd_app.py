from flask import Flask,request
from supabase import create_client, Client
import requests
from datetime import datetime

app = Flask(__name__)

# --- CONFIGURATION ---
SUPABASE_URL = "https://exaqqticwwunrhusowrv.supabase.co"
SUPABASE_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImV4YXFxdGljd3d1bnJodXNvd3J2Iiwicm9sZSI6ImFub24iLCJpYXQiOjE3NzQzNjc4MzYsImV4cCI6MjA4OTk0MzgzNn0.lSCfoxZLHJlbO2av31HGKXYY3jyR41sPYevGZc8n-X4"
supabase = create_client(SUPABASE_URL, SUPABASE_KEY)

@app.route("/ussd", methods=['POST'])
def ussd_handler():
    request_data = request.values
    text = request_data.get("text", "")
    phone_number = request_data.get("phoneNumber", "")
    
    levels = text.split('*')
    response = ""
    #SEARCH FOR EXISTING FARMERS
    # --- 1. REMEMBER FARMER LOGIC ---
    saved_name = None
    try:
        # Check if phone exists in Supabase
        user_check = supabase.table("Predictions").select("name").eq("phone_number", phone_number).limit(1).execute()
        if user_check.data:
            saved_name = user_check.data[0]['name']
    except Exception as e:
        print(f"DB Lookup Error: {e}")

    # --- 2. USSD MENU LEVELS ---
    
    # LEVEL 0: Welcome
    if text == "":
        greeting = f"Welcome back, {saved_name}!" if saved_name else "Welcome to SmartFarm"
        response = f"CON {greeting}\n1. Start Prediction"
    
    # LEVEL 1: Country
    elif text == "1":
        response = "CON Select Country:\n1. India\n2. Nigeria"
    
    # LEVEL 2: Name (Skip/Confirm if known)
    elif len(levels) == 2:
        if saved_name:
            response = f"CON Using saved name: {saved_nam.e}\n1. Continue\n2. Change Name"
        else:
            response = "CON Enter your Name:"
    
    # LEVEL 3: Crop
    elif len(levels) == 3:
        response = "CON Select Crop:\n1. Maize\n2. Rice\n3. Soyabean"
    
    # LEVEL 4: Season
    elif len(levels) == 4:
        response = "CON Select Season:\n1. Rainy (Kharif)\n2. Dry (Rabi)\n3. Whole Year"
    
    # LEVEL 5: State
    elif len(levels) == 5:
        response = "CON Enter State (e.g. Kano or Punjab):"

    # LEVEL 6: Year
    elif len(levels) == 6:
        response = "CON Enter Year (e.g. 2025):"

    # LEVEL 7: Area
    elif len(levels) == 7:
        response = "CON Farm Area (Hectares):"

    # --- NEW CATEGORY LEVELS (Matching your Streamlit changes) ---

    # LEVEL 8: Rainfall
    elif len(levels) == 8:
        response = "CON Annual Rainfall Level:\n1. Low\n2. Medium\n3. High"

    # LEVEL 9: Fertilizer
    elif len(levels) == 9:
        response = "CON Fertilizer Usage:\n1. None\n2. Low\n3. Medium\n4. High"

    # LEVEL 10: Pesticide
    elif len(levels) == 10:
        response = "CON Pesticide Usage:\n1. None\n2. Low\n3. Medium\n4. High"

    # LEVEL 11: Temperature
    elif len(levels) == 11:
        response = "CON Temperature Condition:\n1. Cool\n2. Normal\n3. Hot"

    # LEVEL 12: Final Calculation & Save
    elif len(levels) == 12:
        try:
            # 1. MAP THE CATEGORIES TO NUMBERS (Same as your Streamlit code)
            rain_map = {"1": 700, "2": 1400, "3": 2200}
            fert_map = {"1": 0, "2": 5000, "3": 15000, "4": 30000}
            pest_map = {"1": 0, "2": 5000, "3": 15000, "4": 30000}
            temp_map = {"1": 22, "2": 28, "3": 34}

            # 2. EXTRACT DATA
            is_nigerian = (levels[1] == "2")
            
            # Name Logic: Handle the "Change Name" option
            if saved_name and levels[2] == "1":
                name = saved_name
            else:
                name = levels[2]

            crop_map = {"1": "Maize", "2": "Rice", "3": "Soyabean"}
            crop = crop_map.get(levels[3], "Maize")
            
            season_map = {"1": "Kharif", "2": "Rabi", "3": "Whole Year"}
            season = season_map.get(levels[4], "Kharif")

            actual_state = levels[5]
            model_state = "Maharashtra" if is_nigerian else actual_state

            # Mapping the new category selections
            annual_rainfall = rain_map.get(levels[8], 1400)
            fertilizer = fert_map.get(levels[9], 15000)
            pesticide = pest_map.get(levels[10], 15000)
            avg_temp = temp_map.get(levels[11], 28)
            
            # Temperature logic from your app.py
            max_temp = avg_temp + 5
            min_temp = avg_temp - 4

            # 3. PREPARE API PAYLOAD
            api_payload = {
                "Crop_Year": int(levels[6]),
                "Area": float(levels[7]),
                "Annual_Rainfall": annual_rainfall,
                "Fertilizer": fertilizer,
                "Pesticide": pesticide,
                "Avg_Temperature": avg_temp,
                "Max_Temperature": max_temp,
                "Min_Temperature": min_temp,
                f"Crop_{crop}": 1,
                f"Season_{season}": 1,
                f"State_{model_state}": 1
            }

            # 4. CALL API & SAVE
            api_url = "http://127.0.0.1:8001/predict"
            api_res = requests.post(api_url, json=api_payload)
            yield_val = api_res.json()['predicted_yield']

            prediction_record = {
                "name": name,
                "phone_number": phone_number,
                "Date_recorded": datetime.now().isoformat(),
                "Crop": crop,
                "state": actual_state,
                "Predicted_yield": yield_val,
                "country": "Nigeria" if is_nigerian else "India"
            }
            supabase.table("Predictions").insert(prediction_record).execute()

            msg = "\nNote: Global data used for NG." if is_nigerian else ""
            response = f"END Hi {name}, yield: {yield_val:.2f} tons/ha.{msg}\nRecord saved!"

        except Exception as e:
            print(f"Error: {e}")
            response = "END Error processing prediction. Try again."

    return response

if __name__ == "__main__":
    app.run(port=5000, debug=False)