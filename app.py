import streamlit as st
import json
import os
import sys
import ee

# ✅ ADD THIS (VERY IMPORTANT)
sys.path.append(os.path.abspath("src"))

st.set_page_config(page_title="GeoCrop-Survey", layout="wide")

# ====================== GEE INITIALIZATION ======================
YOUR_PROJECT_ID = "gen-lang-client-0251401255"
try:
    ee.Initialize(project=YOUR_PROJECT_ID)
    st.sidebar.success("✅ GEE Connected")
except Exception as e:
    st.sidebar.error(f"GEE Error: {e}")

# ====================== LANGUAGE ======================
lang_options = {"English": "en", "हिंदी": "hi", "मराठी": "mr"}
selected_lang = st.sidebar.selectbox("🌐 Language / भाषा", list(lang_options.keys()))
lang_code = lang_options[selected_lang]

def load_translations(lang):
    path = f"translations/{lang}.json"
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    return {}

trans = load_translations(lang_code)
st.session_state.trans = trans
st.session_state.lang_code = lang_code

st.title("🌾 GeoCrop-Survey")

# Pass trans and lang_code to pages via session_state
st.session_state.trans = trans
st.session_state.lang_code = lang_code

page = st.sidebar.radio("Menu", ["👨‍🌾 Farmer Dashboard", "🗺️ Map Studio"])

if page == "👨‍🌾 Farmer Dashboard":
    exec(open("pages/1_Farmer_Dashboard.py", encoding="utf-8").read())
else:
    exec(open("pages/2_Map_Studio.py", encoding="utf-8").read())