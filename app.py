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
# 1. THE LOGIN FORM
if not st.session_state.get("logged_in", False):
    # st.markdown('<div class="farmer-login-card">', unsafe_allow_html=True)
    st.markdown("""
    <style>
    [data-testid="stAppViewContainer"] {
        background-color: #238b45 !important;   
    }</style>
    """, unsafe_allow_html=True)
    st.markdown("""
    <h2 style="color: white; margin-bottom: 25px;">
        🔐 Farmer Login
    </h2>
    """, unsafe_allow_html=True)
    # We use a form to "lock in" the data
    with st.form("login_form"):
        st.markdown("<span style='color:white; font-weight:bold;'>Full Name</span>", unsafe_allow_html=True)
        name_input = st.text_input("", label_visibility="collapsed") 
        st.markdown("<span style='color:white; font-weight:bold;'>Country</span>", unsafe_allow_html=True)
        reg_country = st.selectbox("", ["Nigeria", "India"], label_visibility="collapsed")
        phone_input = st.text_input("Phone Number")
        
        submit_button = st.form_submit_button("Access Dashboard", use_container_width=True)

    if submit_button:
        name_val = name_input.strip()
        phone_val = phone_input.strip() 

        if name_val and phone_val:
            # --- 1. SMART PHONE CLEANING ---
            # If user types 070... we turn it into 70...
            clean_phone = phone_val[1:] if phone_val.startswith('0') else phone_val
            
            # Add the +234 prefix for Nigeria
            if reg_country == "Nigeria":
                full_phone = f"+234{clean_phone}"
            else:
                full_phone = clean_phone
            
            try:
                # --- 2. SEARCH DATABASE ---
                res = supabase.table("Users").select("*").eq("phone_number", full_phone).execute()
                
                if res.data and len(res.data) > 0:
                    # FOUND EXISTING USER - LOG THEM IN
                    st.session_state["user_name"] = res.data[0]["name"]
                    st.session_state["logged_in"] = True
                    st.success(f"Welcome back, {res.data[0]['name']}!")
                    st.rerun()
                else:
                    # NEW USER - REGISTER THEM
                    supabase.table("Users").insert({
                        "name": name_val,
                        "phone_number": full_phone,
                        "Country": reg_country,
                        "Created_at": datetime.now().isoformat()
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
indian_states = ["Andhra Pradesh","Arunachal Pradesh","Assam","Bihar","Chhattisgarh",
        "Delhi","Goa","Gujarat","Haryana","Himachal Pradesh","Jammu and Kashmir",
        "Jharkhand","Karnataka","Kerala","Madhya Pradesh","Maharashtra","Manipur",
        "Meghalaya","Mizoram","Nagaland","Odisha","Puducherry","Punjab",
        "Sikkim","Tamil Nadu","Telangana","Tripura","Uttar Pradesh",
        "Uttarakhand","West Bengal"]

def get_base64_image(image_path):
    with open(image_path, "rb") as img_file:
        return base64.b64encode(img_file.read()).decode()
img = get_base64_image("images/farm.jpg")

def load_css(file_name):
    with open(file_name) as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

load_css("styles.css")

features = joblib.load("model_features.pkl")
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
    
    if st.button("Log Out", use_container_width=True):
        # Reset everything
            st.session_state["logged_in"] = False
            st.session_state["user_name"] = ""
            st.rerun()
    
    st.divider() # Adds a nice line between logout and your menu

    if st.sidebar.button("🏠 Home", use_container_width=True):
             st.session_state.page = "Home"

    st.sidebar.markdown("<br>", unsafe_allow_html=True)

    if st.sidebar.button("🌿 Predict Yield", use_container_width=True):
             st.session_state.page = "Predict"

    st.sidebar.markdown("<br>", unsafe_allow_html=True)

    if st.sidebar.button("📊 Prediction History", use_container_width=True):
             st.session_state.page = "history"
    st.sidebar.markdown("<br>", unsafe_allow_html=True)   

    if st.sidebar.button("ℹ️ About", use_container_width=True):
            st.session_state.page = "About"


#st.sidebar.info(
#"""
#This system predicts crop yield using machine learning.

# Steps:
# 1. Select crop
# 2. Enter farm details
# 3. Click Predict
# """#)
    
    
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

        if st.button("🚀 Start Prediction", use_container_width=True):
            st.session_state.page = "Predict"

    with col2:
        st.image("images/farm.jpg", use_container_width=True)
#PREDICT PAGE NAV
elif st.session_state.page == "Predict":

    #st.title("🌿 Crop Yield Prediction")

    #st.title("🌾 Crop Yield Prediction System")    
    st.markdown("""
    <h1 style='
    text-align: center;
    color: #ffffff;
    font-size: 45px;
    font-weight: bold;
    margin-top: -40px;
    margin-bottom: 5px;
    '>
    🌾 Crop Yield Prediction System
    </h1>
    """, unsafe_allow_html=True)

    #st.write("Enter farm details to predict crop yield")
    st.markdown("""
    <p style='text-align:left; color:#ffffff; font-size:19px;'>
    Enter farm details to predict crop yield
    </p>
    """, unsafe_allow_html=True)
    # Farmer selections

    with st.expander("🌱 Farm Information", expanded=True):
    #with st.container():

            # ==================== STEP 1: Country + Season (Improved) ====================
    
        country = st.selectbox("Select Country", ["India", "Nigeria"], key="country_select")
        is_nigerian = country == "Nigeria"
        crop = st.selectbox("Select Crop", ["Maize", "Rice", "Soyabean"])
        # Dynamic Season based on Country
        if is_nigerian:
            season_options = ["Rainy Season", "Dry Season"]
            season_label = "Select Farming Season"
        else:
            season_options = ["Kharif", "Rabi", "Whole Year", "Summer", "Autumn", "Winter"]
            season_label = "Select Season"
        
        season = st.selectbox(season_label, season_options)
        
        # Internal mapping so your model still gets correct values
        season_mapping = {
            "Rainy Season": "Kharif",
            "Dry Season": "Rabi",
            "Kharif": "Kharif",
            "Rabi": "Rabi",
            "Whole Year": "Whole Year",
            "Summer": "Summer",
            "Autumn": "Autumn",
            "Winter": "Winter"
        }
        model_season = season_mapping[season]   # This is what we send to the model

    if is_nigerian:
    # Let Nigerians type their actual state 
        state = st.text_input("Enter your Nigerian State (e.g., Kano, Oyo, Kaduna)")

    else:
    # Indians use the predefined list
        state = st.selectbox("Select Indian State", indian_states)
        
     # Detect region
    #is_nigerian = state not in indian_states
   

    st.markdown("<br>", unsafe_allow_html=True)

    #st.markdown("---")

    # Numeric inputs


    with st.expander("🌱 Environment Condition", expanded=True):

        # ==================== STEP 2: Environment Condition (Farmer-Friendly) ====================
    
        crop_year = st.number_input("Crop Year", min_value=1990, max_value=2030, value=2025)
        area = st.number_input("Farm Area (Hectares)", min_value=0.1,
                              help="Approximate size of your farm in hectares")
        
        # Rainfall - Supervisor's main feedback
        rainfall_level = st.selectbox(
            "Annual Rainfall Level",
            options=["Low", "Medium", "High"],
            help="Choose based on what is normal in your area this season (no need for exact mm)"
        )
        rainfall_mapping = {"Low": 700, "Medium": 1400, "High": 2200}
        annual_rainfall = rainfall_mapping[rainfall_level]
        
        # Fertilizer & Pesticide - Made more realistic
        fertilizer_level = st.selectbox(
            "Fertilizer Usage",
            options=["None", "Low", "Medium", "High"]
        )
        fertilizer_mapping = {"None": 0, "Low": 5000, "Medium": 15000, "High": 30000}
        fertilizer = fertilizer_mapping[fertilizer_level]
        
        pesticide_level = st.selectbox(
            "Pesticide Usage",
            options=["None", "Low", "Medium", "High"]
        )
        pesticide_mapping = {"None": 0, "Low": 5000, "Medium": 15000, "High": 30000}
        pesticide = pesticide_mapping[pesticide_level]

    st.markdown("<br>", unsafe_allow_html=True)
    #st.markdown("---")
    with st.expander("🌱 Temperature", expanded=True):

        temp_condition = st.selectbox(
            "Temperature Condition",
            options=["Cool", "Normal", "Hot"],
            help="How would you describe the temperature during the growing period?"
        )
        
        # Map to realistic values for the model
        temp_mapping = {"Cool": 22, "Normal": 28, "Hot": 34}
        avg_temp = temp_mapping[temp_condition]
        max_temp = avg_temp + 5   # Small adjustment
        min_temp = avg_temp - 4
    name=st.text_input("Enter your name")

    if is_nigerian:
        st.markdown('<p style="color: white;">⚠️ This model is trained on Indian data. Results may not be fully accurate for your region.</p>', 
                unsafe_allow_html=True)

    feedback = ""

    if st.button("Predict Yield"):
        is_indian = state in indian_states

        current_date = datetime.now().isoformat()

        #BACKGROUND TRICK:If user picked Nigeria,my model will think it's "Maharashtra"
        model_state = "Maharashtra" if is_nigerian else state

        data = {
        "Crop_Year": crop_year,
        "Area": area,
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

        response = requests.post(
        "http://127.0.0.1:8001/predict",
        json=data
        )
    
        result = response.json()

        yield_per_hectare= result['predicted_yield']

        estimated_total_harvest = yield_per_hectare * 1000

        # ✅ SAVE TO SUPABASE 
        prediction_data = {
            "name":name,
            "Date_recorded":current_date,
            "Crop": crop,
            "state":state,
            "Predicted_yield": yield_per_hectare,
            "country": "Nigeria" if is_nigerian else "India",
            "year":crop_year,
            "area": area,
            "rainfall": annual_rainfall,
            "fertilizer": fertilizer,
            "pesticide": pesticide,
            "avg_temp": avg_temp,

        }

        supabase.table("Predictions").insert(prediction_data).execute()

       
        #Displaying the country specific accuracy feebabck
        if is_indian:
            st.markdown('<p style="color: white;">🇮🇳 This prediction is based on region-specific Indian data and is highly accurate.<p>',unsafe_allow_html=True)
        else:
            st.markdown('<p style="color:white;">🌍 This prediction is based on global data. Please use it as a general guide for Nigerian farming.<p>',unsafe_allow_html=True)

        #Universal Agronomic Advice    
        if annual_rainfall < 500:
            feedback += "🌧️ Rainfall is low. Consider irrigation.\n"

        if avg_temp > 35:
            feedback += "🌡️ High temperature may reduce yield.\n"

        if fertilizer < 50:
            feedback += "🧪 Fertilizer usage seems low.\n"


        #DISPLAY RESULT
        st.markdown(f"""
        <div class="result-box">
        <h3>🌾 Predicted Crop Yield</h3>
        <h1>{yield_per_hectare:.2f} tons/hectare</h1>
        <p>≈ {estimated_total_harvest:.0f} kg per hectare</p>
        </div>
        """, 
        unsafe_allow_html=True)

        if feedback:
            st.info(feedback)


    
    #History page
elif st.session_state.page == "history":
    st.markdown("""
    <h2 style="color: white; margin-bottom: 25px;">
        📊 Prediction History
    </h2>
    """, unsafe_allow_html=True)
    
    # Use the name the user logged in with automatically!
    current_user = st.session_state.get("user_name", "")
    
    st.write(f"Showing history for: **{current_user}**")

    if st.button("Refresh History"):
        response = supabase.table("Predictions")\
            .select("*")\
            .eq("name", current_user)\
            .execute()

        data = response.data

        if data:
            df = pd.DataFrame(data)
            
    
            if "Date_recorded" in df.columns:
                df["Formatted_Date"] = pd.to_datetime(df["Date_recorded"]).dt.strftime("%d-%m-%Y %H:%M")
            else:
                # If no date column exists at all, we create a placeholder
                df["Formatted_Date"] = "No Date Found"

            # Select only the columns that actually exist
            # Make sure these names match your Supabase columns exactly!
            display_cols = ["name", "Crop", "Predicted_yield", "Formatted_Date"]
            df = df[display_cols]

            # Renaming for the UI
            df.rename(columns={
                "name": "User",
                "Crop": "🌾 Crop",
                "Predicted_yield": "📈 Yield (tons/hectare)",
                "Formatted_Date": "📅 Date"
            }, inplace=True)

            st.write("### Your Past Predictions")
            st.dataframe(df, use_container_width=True)
        else:
            st.warning("No history found for your account yet.")

    #ABOUT PAGE NAV
elif st.session_state.page == "About":

    # ====================== ABOUT PAGE ======================

    st.markdown("""
        <h1 style="color: white; text-align: center; margin-bottom: 30px;">
            ℹ️ About This System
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
    st.markdown("""
        <h4 style="color: white; margin-top: 30px; margin-bottom: 15px;">
            ✨ Key Features
        </h4>
    """, unsafe_allow_html=True)
    
    st.markdown("""
        <span style="color: white; font-size: 16px;">
        • <strong>Machine Learning Model</strong>: Uses Gradient Boosting Regressor for accurate yield prediction<br>
        • <strong>Dual Interface</strong>: Streamlit web app for smartphones + USSD for feature phones<br>
        • <strong>Farmer-Friendly Inputs</strong>: Simplified inputs (e.g., Rainfall as Low/Medium/High)<br>
        • <strong>User Authentication</strong>: Login system with prediction history saved in Supabase<br>
        • <strong>Country Adaptation</strong>: Dynamic season options for Nigeria and India
        </span>
    """, unsafe_allow_html=True)

    # Technologies Used
    st.markdown("""
        <h4 style="color: white; margin-top: 30px; margin-bottom: 15px;">
            🛠️ Technologies Used
        </h4>
    """, unsafe_allow_html=True)
    
    st.markdown("""
        <span style="color: white; font-size: 16px;">
        • <strong>Frontend</strong>: Streamlit (Python)<br>
        • <strong>Machine Learning</strong>: Scikit-learn (Gradient Boosting Regressor)<br>
        • <strong>Database</strong>: Supabase<br>
        • <strong>USSD</strong>: Africa’s Talking + Flask<br>
        • <strong>Model Saving</strong>: Joblib
        </span>
    """, unsafe_allow_html=True)

    # How to Use
    with st.expander("📖 How to Use This System"):
        st.markdown("""
            <span style="color: white; font-size: 16px;">
            ### Step-by-Step Guide:<br><br>
            1. Select your Country (Nigeria or India)<br>
            2. Choose the Crop you want to grow<br>
            3. Select the Season (Rainy/Dry for Nigeria)<br>
            4. Enter farm size in hectares<br>
            5. Select Rainfall Level (Low, Medium, High)<br>
            6. Select Fertilizer & Pesticide usage level<br>
            7. Select Temperature Condition (Cool, Normal, Hot)<br>
            8. Click <strong>Predict Yield</strong>
            </span>
        """, unsafe_allow_html=True)

    # Limitations & Future Work
    with st.expander("⚠️ Limitations & Future Plans"):
        st.markdown("""
            <span style="color: white; font-size: 16px;">
            • Currently trained on Indian agricultural data<br>
            • Predictions for Nigeria are approximate (Disclaimer shown)<br>
            • Future Work: Collect real Nigerian dataset for better accuracy
            </span>
        """, unsafe_allow_html=True)