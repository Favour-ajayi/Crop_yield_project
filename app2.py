import streamlit as st
import pandas as pd
import requests
import joblib
import base64
from datetime import datetime
from supabase import create_client, Client
SUPABASE_URL = "https://exaqqticwwunrhusowrv.supabase.co"
SUPABASE_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImV4YXFxdGljd3d1bnJodXNvd3J2Iiwicm9sZSI6ImFub24iLCJpYXQiOjE3NzQzNjc4MzYsImV4cCI6MjA4OTk0MzgzNn0.lSCfoxZLHJlbO2av31HGKXYY3jyR41sPYevGZc8n-X4"

supabase = create_client(SUPABASE_URL, SUPABASE_KEY)


# --- LOGIN SECTION ---
if not st.session_state.get("logged_in", False):
    st.markdown("""
    <style>
    [data-testid="stAppViewContainer"] {
        background-color: #238b45 !important;   
    }
    label, .stWidgetLabel p {
        color: white !important;
        font-weight: bold !important;
    }
    </style>
    """, unsafe_allow_html=True)

    st.markdown("<h2 style='color: white; margin-bottom: 25px;'>🔐 Farmer Login (Nigeria)</h2>", unsafe_allow_html=True)

    with st.form("login_form"):
        st.markdown("<span style='color:white; font-weight:bold;'>Full Name</span>", unsafe_allow_html=True)
        name_input = st.text_input("Full Name", label_visibility="collapsed", placeholder="Enter your full name") 
        
        st.markdown("<span style='color:white; font-weight:bold;'>Phone Number</span>", unsafe_allow_html=True)
        phone_input = st.text_input("Phone Number", label_visibility="collapsed", placeholder="e.g. 08012345678")
        
        submit_button = st.form_submit_button("Access Dashboard", width='stretch')

    if submit_button:
        name_val = name_input.strip()
        phone_val = phone_input.strip() 

        if name_val and phone_val:
            # --- 1. SMART PHONE CLEANING (NIGERIA SPECIFIC) ---
            # Remove leading 0 and add +234
            clean_phone = phone_val[1:] if phone_val.startswith('0') else phone_val
            full_phone = f"+234{clean_phone}"
            
            try:
                # --- 2. SEARCH DATABASE ---
                res = supabase.table("Users_NG").select("*").eq("Phone_number", full_phone).execute()
                
                if res.data and len(res.data) > 0:
                    # FOUND EXISTING USER
                    st.session_state["user_name"] = res.data[0]["name"]
                    st.session_state["logged_in"] = True
                    st.success(f"Welcome back, {res.data[0]['name']}!")
                    st.rerun()
                else:
                    # REGISTER NEW NIGERIAN USER
                    supabase.table("Users_NG").insert({
                        "name": name_val,
                        "Phone_number": full_phone,
                        #"Country": "Nigeria", # Hardcoded
                        "Date_recorded": datetime.now().isoformat()
                    }).execute()
                    st.session_state["user_name"] = name_val
                    st.session_state["logged_in"] = True
                    st.success("Registration Successful!")
                    st.rerun()
                
            except Exception as e:
                st.error(f"Database Error: {e}")
        else:
            st.warning("⚠️ Please fill in all fields.")
    
    st.stop()

# --- NIGERIAN STATES LIST ---
states = [
    "Abia", "Adamawa", "Akwa Ibom", "Anambra", "Bauchi", "Bayelsa", "Benue", "Borno", 
    "Cross River", "Delta", "Ebonyi", "Edo", "Ekiti", "Enugu", "FCT - Abuja", "Gombe", 
    "Imo", "Jigawa", "Kaduna", "Kano", "Katsina", "Kebbi", "Kogi", "Kwara", "Lagos", 
    "Nasarawa", "Niger", "Ogun", "Ondo", "Osun", "Oyo", "Plateau", "Rivers", "Sokoto", 
    "Taraba", "Yobe", "Zamfara"
]

# --- UTILITY FUNCTIONS ---
def get_base64_image(image_path):
    try:
        with open(image_path, "rb") as img_file:
            return base64.b64encode(img_file.read()).decode()
    except:
        return "" # Returns empty if image not found

def load_css(file_name):
    with open(file_name) as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)
load_css('styles.css')

features = joblib.load("model_features2.pkl")
# st.write(features)
with st.sidebar:
# Initialize page state
    if "page" not in st.session_state:
        st.session_state.page = "Home"
    #SIDE BAR
    st.sidebar.title ("🌾 Smart Farming System")

# Navigation buttons
#st.sidebar.markdown("### Navigation")

    st.write(f"👤 User: **{st.session_state.get('user_name', 'Farmer')}**")
    
    if st.button("Log Out", width='stretch'):
        # Reset everything
            st.session_state["logged_in"] = False
            st.session_state["user_name"] = ""
            st.rerun()
    
    st.divider() # Adds a nice line between logout and your menu

    if st.sidebar.button("🏠 Home", width='stretch'):
             st.session_state.page = "Home"

    st.sidebar.markdown("<br>", unsafe_allow_html=True)

    if st.sidebar.button("🌿 Predict Yield", width='stretch'):
             st.session_state.page = "Predict"

    st.sidebar.markdown("<br>", unsafe_allow_html=True)

    if st.sidebar.button("📊 Prediction History", width='stretch'):
             st.session_state.page = "history"
    st.sidebar.markdown("<br>", unsafe_allow_html=True)   

    if st.sidebar.button("ℹ️ About", width='stretch'):
            st.session_state.page = "About"

#HOME PAGE NAV
if st.session_state.page == "Home":

    col1, col2 = st.columns([1.2, 1], gap="large")  # image slightly bigger

    with col1:
        st.markdown("""
        <h1 style='font-size: 48px; color: white;
        text-align:left;'>
        🌾AI-Powered crop Yield Prediction System
        </h1>

        <p style='font-size:18px; color:#e8f5e9; padding-right:40px;'>
        Predict your crop yield easily using machine learning.
        Make smarter farming decisions with accurate insights.
        </p>
        """, unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)

        if st.button("🚀 Start Prediction",width='stretch'):
            st.session_state.page = "Predict"

    with col2:
        st.image("images/farm.jpg", width='stretch')

# PREDICT PAGE NAV
elif st.session_state.page == "Predict":

    st.markdown("<h1 style='text-align: center; color: white;'> Nigeria(🇳🇬) Yield Predictor</h1>", unsafe_allow_html=True)

    with st.form("nigeria_prediction_form"):
        # We only show the 3 crops you confirmed
        crop_val = st.selectbox("Select Crop", ["Rice", "Maize", "Cassava"])
        state_val = st.selectbox("Select State", states)
        season_val = st.selectbox("Select Season", ["Wet", "Dry", "Annual"])
        
        col1, col2 = st.columns(2)
        with col1:
            year_val = st.number_input("Planting Year", value=2026)
        with col2:
            # Using numbers 1-12 as seen in Screenshot (579).png
            month_val = st.number_input("Planting Month (1-12)", min_value=1, max_value=12, value=5)

        area_val = st.number_input("Farm Area (Hectares)", min_value=0.1)

        submit_btn = st.form_submit_button("Predict Yield", width='stretch')

    if submit_btn:
        # 1. Base numeric features
        input_data = {
            "Planting_Year": int(year_val),
            "Planting_Month": int(month_val),
            "Area": float(area_val)
        }

        # 2. Manual One-Hot Encoding to match your X_encoded = pd.get_dummies logic
        for c in ["Rice", "Maize", "Cassava"]:
            input_data[f"Crop_{c}"] = 1 if crop_val == c else 0
            
        for s in ["Wet", "Dry", "Annual"]:
            input_data[f"Season_{s}"] = 1 if season_val == s else 0
            
        for st_name in states:
            # This creates 'State_Lagos', 'State_Kano', etc.
            input_data[f"State_{st_name}"] = 1 if state_val == st_name else 0

        try:
            # 3. Send to FastAPI
            response = requests.post("http://127.0.0.1:8001/predict", json=input_data)
            
            if response.status_code == 200:
                prediction = response.json()['predicted_yield']
                
                # Display Styled Result
                total_tons = prediction * area_val
                total_kg = total_tons * 1000          # 1 ton = 1000 kg
                total_bags = total_kg / 50            # 1 bag = 50 kg

                
                st.success(f"Prediction Successful for {state_val}!")
                st.markdown(f"""
                <div style="background-color: white; padding: 20px; border-radius: 10px; text-align: center; border: 2px solid #238b45;">
                    <h3 style="color: #238b45;">🌾 Predicted Yield</h3>
                    <h1 style="color: black;">{prediction:.2f} Tons/Ha</h1>
                    <p style="color: gray;">Total for {area_val} Ha: <strong>{prediction * area_val:.2f} Tons</strong></p>
                    <p style="color: gray;">That is about: <strong>{total_kg:,.0f} kg</strong> &nbsp;|&nbsp; <strong>{total_bags:,.0f} bags of 50kg</strong> 🛍️</p>
                </div>
                """, unsafe_allow_html=True)
                
                # 4. SAVE TO SUPABASE (Using your new Predictions_NG table)
                supabase.table("Predictions_NG").insert({
                    "name": st.session_state.get('user_name', 'Farmer'),
                    "Crop": crop_val,
                    "Season":season_val,
                    "State": state_val,
                    "Predicted_yield": float (prediction),
                    "Planting_year": int (year_val),
                    "Planting_month": int(month_val),
                    "Area": float(area_val),
                    "Date_recorded": datetime.now().isoformat()
                }).execute()
            else:
                st.error("API Error: The model could not process this request.")

        except Exception as e:
            st.error(f"Connection Error: Is your FastAPI (api.py) running? {e}")

# History page
elif st.session_state.page == "history":
    st.markdown("""
    <h2 style="color: white; margin-bottom: 25px;">
        📊 Prediction History
    </h2>
    """, unsafe_allow_html=True)
    
    current_user = st.session_state.get("user_name", "")
    st.write(f"Showing history for: **{current_user}**")

    # AUTO-LOAD (No button needed, much better for defense!)
    try:
        # 1. CHANGE 'Predictions' TO 'Predictions_NG'
        response = supabase.table("Predictions_NG")\
            .select("*")\
            .eq("name", current_user)\
            .order("Date_recorded", desc=True)\
            .execute()

        data = response.data

        if data:
            df = pd.DataFrame(data)
            
            if "Date_recorded" in df.columns:
                df["Formatted_Date"] = pd.to_datetime(df["Date_recorded"]).dt.strftime("%d-%m-%Y %H:%M")
            
            # 2. MATCH YOUR NIGERIAN COLUMN NAMES (State, Planting_Year, Area)
            # Make sure these match the capital letters in your model/database!
            display_cols = ["Crop", "state", "Area", "Predicted_yield", "Formatted_Date"]
            
            # Safety check to only use columns that exist
            available_cols = [c for c in display_cols if c in df.columns]
            df_display = df[available_cols].copy()

            # 3. RENAMING FOR UI
            df_display.rename(columns={
                "state": "📍 State",
                "Crop": "🌾 Crop",
                "Area": "📐 Area (Ha)",
                "Predicted_yield": "📈 Yield (Tons/Ha)",
                "Formatted_Date": "📅 Date"
            }, inplace=True)

            st.write("### Your Past Predictions")
            st.dataframe(df_display, width='stretch', hide_index=True)
        else:
            st.warning("No history found for your account yet. Make a prediction first!")

    except Exception as e:
        st.error(f"Error fetching history: {e}")
 #ABOUT PAGE NAV
elif st.session_state.page == "About":

    # ====================== ABOUT PAGE ======================

    st.markdown("""
        <h1 style="color: white; text-align: center; margin-bottom: 30px;">
            ℹ️ About Our System
        </h>
    """, unsafe_allow_html=True)

    st.markdown("""
        <h3 style="color: white; text-align: center; margin-bottom: 20px;">
            Crop Yield Prediction System
        </h3>
    """, unsafe_allow_html=True)

    st.markdown("""
        <span style="color: white; font-size: 16px;">
        This intelligent system helps farmers predict crop yield using <strong>Machine Learning</strong>. 
        It aims to solve the problem of unreliable traditional yield estimation methods by providing 
        data-driven predictions that are accessible to both smartphone and feature phone users.
        </span>
    """, unsafe_allow_html=True)

    # Key Features
    col1, col2 = st.columns(2)

    with col1:
        st.markdown("""
        <h4 style="color: white; margin-top: 30px; margin-bottom: 15px;">
            ✨ Key Features
        </h4>
        """, unsafe_allow_html=True)
    
        st.markdown("""
        <span style="color: white; font-size: 16px;">
        • <strong>Accurate Prediction</strong>: Uses Gradient Boosting Regressor for accurate yield prediction<br>
        • <strong>Universal Access</strong>: Streamlit web app for smartphones + USSD for feature phones<br>
        • <strong>Simplified Experience</strong>: Farmer-focused, intuitive input options.<br>
        • <strong>Cloud Integration</strong>: Login system with prediction history saved in Supabase<br>
        </span>
        """, unsafe_allow_html=True)

    with col2:
    # Technologies Used
        st.markdown("""
        <h4 style="color: white; margin-top: 30px; margin-bottom: 15px;">
        🛠️ View Technical Architecture
        </h4>
    """, unsafe_allow_html=True)
    
        st.markdown("""
        <span style="color: white; font-size: 16px;">
        • <strong>Frontend</strong>: Streamlit, providing a responsive and interactive user experience.<br>
        • <strong>Machine Learning</strong>: Built with Scikit-learn; models optimized with Joblib.<br>
        • <strong>Data Persistence</strong>: FSupabase handles our database and user authentication.<br>
        • <strong>USSD Gateway</strong>: Powered by Africa’s Talking and a custom Flask backend.<br>
        </span>
        """, unsafe_allow_html=True)


    st.subheader("💡 Why It Matters")
    st.info("""
    Traditional yield estimation is often guesswork. Our system brings scientific precision to the farm, 
    helping farmers optimize their resources and improve their harvest security through technology.
    """)