import streamlit as st
import pandas as pd
import requests
import joblib
import re
import csv
import os
import bcrypt
import base64
from datetime import datetime
from supabase import create_client, Client

supabase = create_client(st.secrets["supabase"]["url"], st.secrets["supabase"]["key"])

# --- HELPERS FOR THE NEW LOGIN PAGES ---
def go(page):
    st.session_state.auth_page = page

@st.cache_data
def img_b64(path):
    with open(path, "rb") as f:
        return base64.b64encode(f.read()).decode()

def save_message(name, email, message):
    new_file = not os.path.exists("contact_messages.csv")
    with open("contact_messages.csv", "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        if new_file:
            writer.writerow(["time", "name", "email", "message"])
        writer.writerow([datetime.now().isoformat(timespec="seconds"), name, email, message])

@st.dialog("Contact us")
def contact_dialog():
    name = st.text_input("Name")
    email = st.text_input("Email")
    message = st.text_area("Message", height=150)
    if st.button("Send message", type="primary", use_container_width=True):
        if name.strip() and email.strip() and message.strip():
            save_message(name, email, message)
            st.success("Thanks! Your message has been sent.")
        else:
            st.warning("Please fill in all fields.")

def normalize_phone(p):
    p = re.sub(r"[^\d+]", "", p)
    if p.startswith("+234"):
        return p
    if p.startswith("234"):
        return "+" + p
    if p.startswith("0"):
        p = p[1:]
    return "+234" + p

def sign_up(name, phone, password):
    full_phone = normalize_phone(phone)
    if not re.fullmatch(r"\+234\d{10}", full_phone):
        return False, "Please enter a valid Nigerian phone number."
    existing = supabase.table("Users_NG").select("Phone_number").eq("Phone_number", full_phone).execute()
    if existing.data:
        return False, "That phone number is already registered. Please log in."
    pw_hash = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()
    supabase.table("Users_NG").insert({
        "name": name,
        "Phone_number": full_phone,
        "password_hash": pw_hash,
        "Date_recorded": datetime.now().isoformat(),
    }).execute()
    return True, name

def log_in(phone, password):
    full_phone = normalize_phone(phone)
    res = supabase.table("Users_NG").select("*").eq("Phone_number", full_phone).execute()
    if not res.data:
        return False, "Wrong phone number or password."
    user = res.data[0]
    stored = user.get("password_hash")
    if stored and bcrypt.checkpw(password.encode(), stored.encode()):
        return True, user["name"]
    return False, "Wrong phone number or password."

def save_google_user(name, email):
    existing = supabase.table("Users_NG").select("email").eq("email", email).execute()
    if not existing.data:
        supabase.table("Users_NG").insert({
            "name": name,
            "email": email,
            "Date_recorded": datetime.now().isoformat(),
        }).execute()

# --- LOGIN SECTION ---
# If someone came back from Google login, let them in
if st.user.is_logged_in and not st.session_state.get("logged_in", False):
    try:
        save_google_user(st.user.name, st.user.email)
    except Exception as e:
        print("save_google_user error:", e)
    st.session_state["logged_in"] = True
    st.session_state["user_name"] = st.user.name

if not st.session_state.get("logged_in", False):
    st.set_page_config(page_title="Nigeria Smart Farm", page_icon="🌱", layout="wide")

    if "auth_page" not in st.session_state:
        st.session_state.auth_page = "hero"

    bg = img_b64("images/farm.jpg")

    st.markdown(f"""
<style>
.stApp {{
    background-image:
        linear-gradient(rgba(4,30,16,0.80), rgba(4,30,16,0.65)),
        url("data:image/jpeg;base64,{bg}");
    background-size: cover;
    background-position: center;
    background-attachment: fixed;
}}
header[data-testid="stHeader"] {{ background: transparent; }}
.block-container {{ padding-top: 1.5rem; max-width: 1100px; }}
.stApp h1, .stApp p, .stApp li, .stApp span {{ color: #eef7f0; }}
.logo {{ font-size: 1.3rem; font-weight: 700; color: white; }}
.badge {{
    display: inline-block; padding: 6px 14px; border-radius: 999px;
    background: rgba(34,197,94,0.18); color: #4ade80; font-weight: 600;
    margin-top: 3rem;
}}
.hero-title {{ font-size: 3.4rem; font-weight: 800; line-height: 1.1; margin: 1rem 0; color: white; }}
.hero-title span {{ color: #4ade80; }}
.hero-sub {{ font-size: 1.15rem; color: #c9dccd; max-width: 560px; margin-bottom: 1.5rem; }}
.checks {{ margin-top: 1.5rem; color: #c9dccd; line-height: 2; }}
button[data-testid="stBaseButton-primary"] {{
    background: #12907f; border: none; color: white; border-radius: 999px; font-weight: 600;
}}
button[data-testid="stBaseButton-secondary"] {{
    background: transparent; border: 2px solid white; color: white; border-radius: 999px; font-weight: 600;
}}
</style>
""", unsafe_allow_html=True)

    st.markdown("""
<style>
.section-title { font-size: 2.2rem; font-weight: 800; color: white; text-align: center; margin-bottom: 1.5rem; }
[data-testid="stForm"] { background: transparent; border: none; padding: 0; }
[data-testid="stForm"] input, [data-testid="stForm"] textarea { background: #12201a !important; color: #eef7f0 !important; }
button[data-testid="stBaseButton-primaryFormSubmit"] { background: #12907f; border: none; color: white; border-radius: 999px; font-weight: 600; }
.footer { text-align: center; color: #9fb8a6; margin: 3rem 0 1rem 0; }
div[role="dialog"] { background: #166534 !important; border-radius: 24px; }
div[role="dialog"] h2, div[role="dialog"] label, div[role="dialog"] p { color: #ffffff !important; }
div[role="dialog"] input, div[role="dialog"] textarea { background: #14532d !important; color: #ffffff !important; }
.st-key-auth_card { background: rgba(8,22,16,0.88); border: 1px solid rgba(255,255,255,0.12); border-top: 4px solid #22c55e; border-radius: 24px; padding: 1.5rem; }
.auth-title { font-size: 1.6rem; font-weight: 700; color: white; margin-bottom: 1rem; }
.or-divider { display: flex; align-items: center; gap: 12px; color: #9fb8a6; margin: 1rem 0; }
.or-divider::before, .or-divider::after { content: ""; flex: 1; height: 1px; background: rgba(255,255,255,0.18); }
</style>
""", unsafe_allow_html=True)

    # ---------- HERO PAGE ----------
    if st.session_state.auth_page == "hero":
        nav_logo, _, nav_login, nav_signup = st.columns([5, 3, 1.2, 1.2])
        nav_logo.markdown('<div class="logo">🌱 Nigeria Smart Farm</div>', unsafe_allow_html=True)
        nav_login.button("Log in", on_click=go, args=("login",), width="stretch")
        nav_signup.button("Sign up", on_click=go, args=("signup",), type="primary", width="stretch")

        st.markdown('<div class="badge">Smart farming, simplified</div>', unsafe_allow_html=True)
        st.markdown(
            '<div class="hero-title">Predict your yield. <span>Plan smarter.</span><br>Farm with confidence.</div>',
            unsafe_allow_html=True,
        )
        st.markdown(
            '<div class="hero-sub">Nigeria Smart Farm helps you forecast crop yield, '
            'understand your soil and weather, and make better decisions, all in one dashboard.</div>',
            unsafe_allow_html=True,
        )

        b1, b2, b3, _ = st.columns([1.3, 1.3, 1.3, 3])
        b1.button("Get started", on_click=go, args=("signup",), type="primary", width="stretch")
        b2.button("See how it works", width="stretch")
        if b3.button("Contact us", width="stretch"):
            contact_dialog()

        st.markdown(
            '<div class="checks">✅ Built for Nigerian farmers<br>'
            '✅ Works on your phone<br>'
            '✅ Free to get started</div>',
            unsafe_allow_html=True,
        )
        st.markdown('<div class="footer">© 2026 Nigeria Smart Farm</div>', unsafe_allow_html=True)

    # ---------- LOGIN / SIGN UP PAGE ----------
    else:
        _, mid, _ = st.columns([1, 1.5, 1])
        with mid:
            st.markdown("<div style='height:2rem'></div>", unsafe_allow_html=True)
            is_signup = st.session_state.auth_page == "signup"
            with st.container(key="auth_card"):
                title = "Create your account" if is_signup else "Welcome back"
                st.markdown(f'<div class="auth-title">{title}</div>', unsafe_allow_html=True)
                st.button("Continue with Google", on_click=st.login, width="stretch")
                st.markdown('<div class="or-divider">or use phone number</div>', unsafe_allow_html=True)

                with st.form("auth_form"):
                    if is_signup:
                        full_name = st.text_input("Full name", placeholder="Enter your full name")
                    phone = st.text_input("Phone number", placeholder="e.g. 08012345678")
                    password = st.text_input("Password", type="password")
                    label = "Create account" if is_signup else "Log in"
                    submitted = st.form_submit_button(label, type="primary", width="stretch")

                if submitted:
                    if is_signup:
                        if not (full_name.strip() and phone.strip() and password):
                            st.warning("Please fill in all fields.")
                        elif len(password) < 6:
                            st.warning("Password must be at least 6 characters.")
                        else:
                            try:
                                ok, msg = sign_up(full_name.strip(), phone, password)
                            except Exception:
                                ok, msg = False, "Something went wrong. Please try again."
                            if ok:
                                st.session_state["logged_in"] = True
                                st.session_state["user_name"] = msg
                                st.rerun()
                            else:
                                st.error(msg)
                    else:
                        if not (phone.strip() and password):
                            st.warning("Please enter your phone number and password.")
                        else:
                            try:
                                ok, msg = log_in(phone, password)
                            except Exception:
                                ok, msg = False, "Something went wrong. Please try again."
                            if ok:
                                st.session_state["logged_in"] = True
                                st.session_state["user_name"] = msg
                                st.rerun()
                            else:
                                st.error(msg)

                if is_signup:
                    st.button("Already have an account? Log in", on_click=go, args=("login",))
                else:
                    st.button("New here? Create an account", on_click=go, args=("signup",))

            st.button("← Back to home", on_click=go, args=("hero",))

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
        st.session_state["auth_page"] = "hero"
        if st.user.is_logged_in:
            st.logout()
        else:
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
        🌾AI-Powered Crop Yield Prediction System
        </h1>

        <p style='font-size:18px; color:#e8f5e9; padding-right:40px;'>
        Predict your crop yield easily using machine learning.
        Make smarter farming decisions with accurate insights.
        </p>
        """, unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)

        if st.button("🚀 Start Prediction",width='stretch'):
            st.session_state.page = "Predict"

        st.markdown("""
        <p style='color:#e8f5e9; font-size:14px; margin-top:15px;'>
        🌾 3 Crops &nbsp;·&nbsp; 🗺️ 37 States &nbsp;·&nbsp; 🤖 ML Powered
        </p>
        """, unsafe_allow_html=True)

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

        area_val = st.number_input("Farm Area (Hectares)", min_value=1.0, value=1.0)

        submit_btn = st.form_submit_button("Predict Yield", width='stretch')

        st.markdown("""
        <p style='color:#e8f5e9; font-size:13px;'>
        💡 Tip: Wet season is best for Rice & Cassava in southern states. Dry season suits Maize in northern states.
        </p>
        """, unsafe_allow_html=True)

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
            response = requests.post("http://127.0.0.1:8000/predict", json=input_data)
            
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
    st.markdown(f"<p style='color:white;'>Showing history for: <b>{current_user}</b></p>", unsafe_allow_html=True)
    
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
            display_cols = ["Crop", "State", "Area", "Predicted_yield", "Formatted_Date"]
            
            # Safety check to only use columns that exist
            available_cols = [c for c in display_cols if c in df.columns]
            df_display = df[available_cols].copy()

            # 3. RENAMING FOR UI
            df_display.rename(columns={
                "State": "📍 State",
                "Crop": "🌾 Crop",
                "Area": "📐 Area (Ha)",
                "Predicted_yield": "📈 Yield (Tons/Ha)",
                "Formatted_Date": "📅 Date"
            }, inplace=True)

            # Summary stats
            total = len(df)
            best_yield = df["Predicted_yield"].max()
            top_crop = df["Crop"].value_counts().index[0]
            
            st.markdown(f"""
            <p style='color:white; font-size:14px;'>
            🌾 Total Predictions: <b>{total}</b> &nbsp;·&nbsp; 
            📈 Best Yield: <b>{best_yield:.2f} Tons/Ha</b> &nbsp;·&nbsp; 
            🌱 Top Crop: <b>{top_crop}</b>
            </p>
            """, unsafe_allow_html=True)

            st.markdown("<h3 style='color:white;'>Your Past Predictions</h3>", unsafe_allow_html=True)
            st.dataframe(df_display, width='stretch', hide_index=True)

            # Bar chart - Yield by Crop
            st.markdown("<br>", unsafe_allow_html=True)
            st.markdown("<h4 style='color:white;'>📊 Your Yield by Crop</h4>", unsafe_allow_html=True)
            chart_data = df.groupby("Crop")["Predicted_yield"].mean().reset_index()
            chart_data.columns = ["Crop", "Average Yield (Tons/Ha)"]
            st.bar_chart(chart_data.set_index("Crop"))
            st.markdown("</div>", unsafe_allow_html=True)
        else:
            st.warning("No history found for your account yet. Make a prediction first!")

    except Exception as e:
        st.error(f"Error fetching history: {e}")
 #ABOUT PAGE NAV
elif st.session_state.page == "About":

    # ====================== ABOUT PAGE ======================

    st.markdown("""
    <div style='border: 2px solid white; border-radius: 15px; padding: 30px; margin-bottom: 20px;'>
    
    <h3 style='color:white; text-align:center;'>Crop Yield Prediction System</h3>
    <p style='color:white; font-size:15px;'>
        This intelligent system helps farmers predict crop yield using <b>Machine Learning</b>. 
        It aims to solve the problem of unreliable traditional yield estimation methods by providing 
        data-driven predictions accessible to both smartphone and feature phone users.
    </p>

    <h4 style='color:white;'>💡 Why It Matters</h4>
    <p style='color:white; font-size:15px;'>
        Traditional yield estimation is often guesswork. Our system brings scientific precision to the farm, 
        helping farmers optimize their resources and improve their harvest security through technology.
    </p>

    <hr style='border-color: rgba(255,255,255,0.3);'>

    """, unsafe_allow_html=True)
    st.markdown("<div style='border: 2px solid white; border-radius: 15px; padding: 20px; margin-top:10px;'>", unsafe_allow_html=True)
    # Key Features and Technical Architecture using columns
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("""
        <div style='padding: 10px;'>
        <h4 style='color:white;'>✨ Key Features</h4>
        <p style='color:white; font-size:14px;'>
        • <b>Accurate Prediction:</b> Uses Random Forest for accurate yield prediction<br>
        • <b>Universal Access:</b> Streamlit web app for smartphones + USSD for feature phones<br>
        • <b>Simplified Experience:</b> Farmer-focused, intuitive input options<br>
        • <b>Cloud Integration:</b> Login system with prediction history saved in Supabase
        </p></div>
        """, unsafe_allow_html=True)
    with col2:
        st.markdown("""
        <div style='padding: 10px;'>
        <h4 style='color:white;'>🛠️ Technical Architecture</h4>
        <p style='color:white; font-size:14px;'>
        • <b>Frontend:</b> Streamlit, responsive and interactive user experience<br>
        • <b>Machine Learning:</b> Built with Scikit-learn, Random Forest model<br>
        • <b>Data Persistence:</b> Supabase handles database and user authentication<br>
        • <b>USSD Gateway:</b> Powered by Africa's Talking and a custom Flask backend
        </p>
        </div>
        """, unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)    

    st.markdown("""
   
    <hr style='border-color: rgba(255,255,255,0.3);'>

    <h4 style='color:white;'>📊 Model Performance</h4>
    <p style='color:white; font-size:14px;'>
    • <b>Best Algorithm:</b> Random Forest Regressor (60/40 split)<br>
    • <b>R² Score:</b> 0.586 (58.6% accuracy)<br>
    • <b>RMSE:</b> 3.706 &nbsp;|&nbsp; <b>MAE:</b> 0.701<br>
    • <b>Algorithms Compared:</b> Random Forest, Gradient Boosting, Linear Regression, Decision Tree
    </p>

    <hr style='border-color: rgba(255,255,255,0.3);'>

    <p style='color:rgba(255,255,255,0.7); font-size:13px; text-align:center; margin-top:10px;'>
    Built by <b>Ajayi-Olalekan Favour Ariyo</b> · Mountain Top University · 2025
    </p>

    </div>
        """, unsafe_allow_html=True)