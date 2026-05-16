"""
1_Farmer_Dashboard.py — Smart Crop Advisory System
Photo-based crop analysis using Claude Vision API.
Pune-specific with full Maharashtra crop coverage.
"""

import streamlit as st
import sys, os

# ── Fix import path so model_utils is always found ──────────────────────────
_HERE = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.path.dirname(_HERE)          # one level up (project root)
for _p in [_HERE, _ROOT]:
    if _p not in sys.path:
        sys.path.insert(0, _p)

st.set_page_config(
    page_title="Smart Crop Advisory",
    page_icon="🌾",
    layout="wide"
)

# ── Styles ───────────────────────────────────────────────────────────────────
st.markdown("""
<style>
  [data-testid="stAppViewContainer"] { background: #f7fdf2; }
  .analyze-btn > button {
    background: #dc2626 !important; color: white !important;
    font-size: 18px !important; border-radius: 12px !important;
    padding: 14px !important; width: 100% !important;
  }
  .result-card {
    background: white; border-radius: 16px; padding: 24px;
    box-shadow: 0 2px 12px rgba(0,0,0,.08); margin-top: 16px;
  }
  .health-badge {
    display: inline-block; padding: 4px 16px;
    border-radius: 20px; font-weight: 700; font-size: 14px;
  }
  .advisory-strip {
    background: #eff6ff; border-radius: 10px; padding: 12px 18px;
    margin-top: 12px; font-size: 14px;
  }
  .disease-bad  { background: #fef2f2; border-left: 4px solid #dc2626; }
  .disease-good { background: #f0fdf4; border-left: 4px solid #16a34a; }
  .season-tag {
    display:inline-block;padding:2px 10px;border-radius:12px;
    background:#fef9c3;color:#854d0e;font-size:12px;font-weight:600;
  }
</style>
""", unsafe_allow_html=True)

# ── Language selector ─────────────────────────────────────────────────────────
lang = st.sidebar.selectbox("🌐 Language / भाषा", ["English", "मराठी", "हिंदी"])

LABELS = {
    "English": dict(
        title="Smart Crop Advisory System",
        subtitle="Maharashtra crop coverage · Powered by Claude AI",
        tab_photo="📷 Photo Based", tab_loc="📍 Location Based",
        upload_h="Upload Crop / Field Photo", choose="Choose photo",
        analyze="🔬 Analyze Photo",
        disease="Disease Detected", health="Health",
        stage="Growth Stage", water="Watering", fert="Fertilizer",
        pest="Pest Alert", days="Days to Harvest",
        advisory="Advisory", obs="Observation", conf="Confidence",
        season="Season", zones="Growing Zones",
    ),
    "मराठी": dict(
        title="स्मार्ट पीक सल्ला प्रणाली",
        subtitle="महाराष्ट्र पीक कव्हरेज · Claude AI द्वारे",
        tab_photo="📷 फोटो आधारित", tab_loc="📍 स्थान आधारित",
        upload_h="पीक / शेत फोटो अपलोड करा", choose="फोटो निवडा",
        analyze="🔬 फोटो विश्लेषण करा",
        disease="आढळलेला रोग", health="आरोग्य",
        stage="वाढीचा टप्पा", water="पाणी देणे", fert="खत",
        pest="कीड सतर्कता", days="कापणीचे दिवस",
        advisory="सल्ला", obs="निरीक्षण", conf="विश्वास",
        season="हंगाम", zones="लागवड क्षेत्र",
    ),
    "हिंदी": dict(
        title="स्मार्ट फसल सलाह प्रणाली",
        subtitle="महाराष्ट्र फसल कवरेज · Claude AI द्वारा",
        tab_photo="📷 फोटो आधारित", tab_loc="📍 स्थान आधारित",
        upload_h="फसल / खेत फोटो अपलोड करें", choose="फोटो चुनें",
        analyze="🔬 फोटो विश्लेषण करें",
        disease="रोग पाया गया", health="स्वास्थ्य",
        stage="विकास अवस्था", water="सिंचाई", fert="उर्वरक",
        pest="कीट चेतावनी", days="कटाई के दिन",
        advisory="सलाह", obs="अवलोकन", conf="विश्वास",
        season="मौसम", zones="उत्पादन क्षेत्र",
    ),
}
L = LABELS[lang]

# ── All Maharashtra crops for location tab ────────────────────────────────────
ALL_ADVISORIES = {
    "Cotton":       ("Every 5-7 days",          "Urea 80kg/acre",           "Bollworm — deploy pheromone traps",              180),
    "Sugarcane":    ("Every 7-10 days",          "NPK 120:60:60",            "Pyrilla — release Epipyrops parasitoid",          365),
    "Wheat":        ("Every 10-12 days",         "DAP 50kg/acre",            "Rust — apply propiconazole 25 EC",               120),
    "Rice":         ("Keep flooded 5cm",         "Urea 60kg split 3×",       "Stem borer — drain & spray chlorpyrifos",        130),
    "Jowar":        ("Every 10-15 days",         "Urea 40kg/acre",           "Shoot fly — use carbofuran granules",            100),
    "Bajra":        ("Every 12-15 days",         "Urea 30kg/acre",           "Downy mildew — treat seeds with metalaxyl",       85),
    "Soybean":      ("Every 7-10 days",          "DAP 60kg/acre",            "Yellow mosaic — control whitefly vector",         100),
    "Onion":        ("Every 5-7 days",           "NPK 100:50:50",            "Thrips — spray spinosad 45 SC",                  130),
    "Tomato":       ("Every 3-5 days",           "NPK 120:60:80",            "TLCV — use silver mulch + yellow traps",          90),
    "Groundnut":    ("Every 8-10 days",          "Gypsum 200kg/acre",        "Tikka disease — spray mancozeb 75 WP",           120),
    "Gram":         ("Every 12-15 days",         "DAP 25kg/acre",            "Pod borer — spray Bt (Bacillus thuringiensis)",  100),
    "Tur":          ("Every 10-14 days",         "DAP 30kg/acre",            "Sterility mosaic — rogue out infected plants",   150),
    "Moong":        ("Every 8-10 days",          "Urea 15kg/acre",           "Yellow mosaic — spray imidacloprid 17.8 SL",      65),
    "Grapes":       ("Drip every 2-3 days",      "NPK 200:100:200 kg/acre",  "Downy mildew — spray copper oxychloride",        120),
    "Pomegranate":  ("Drip every 3-4 days",      "NPK 150:75:150 kg/acre",   "Bacterial blight — copper-based spray",          180),
    "Fig":          ("Every 5-7 days via drip",  "FYM 20t + NPK 60:40:40",   "Fig mosaic virus — rogue infected trees",        150),
}

# ── Header ────────────────────────────────────────────────────────────────────
st.title(f"🌾 {L['title']}")
st.caption(L["subtitle"])

tab_photo, tab_loc = st.tabs([L["tab_photo"], L["tab_loc"]])

# ══ PHOTO TAB ════════════════════════════════════════════════════════════════
with tab_photo:
    st.subheader(L["upload_h"])

    col_up, col_geo = st.columns([2, 1])
    with col_up:
        uploaded = st.file_uploader(
            L["choose"], type=["jpg", "jpeg", "png"],
            label_visibility="visible"
        )
    with col_geo:
        st.caption("📍 Optional: Enter coordinates for geo-context")
        lat_in = st.number_input("Latitude",  value=18.52, format="%.4f", step=0.001)
        lon_in = st.number_input("Longitude", value=73.85, format="%.4f", step=0.001)

    if uploaded:
        col_img, _ = st.columns([1, 2])
        with col_img:
            st.image(uploaded, width=280)

    analyze_clicked = st.button(L["analyze"], use_container_width=True, type="primary")

    if analyze_clicked and uploaded:
        with st.spinner("🔬 Analyzing with Claude Vision…"):
            try:
                from model_utils import predict_from_photo
                result = predict_from_photo(uploaded, lat=lat_in, lon=lon_in)
            except Exception as e:
                st.error(f"Analysis error: {e}")
                result = None

        if result:
            r = result
            crop_name = r.get(
                "crop_mr" if lang == "मराठी" else "crop_hi" if lang == "हिंदी" else "crop",
                r["crop"]
            )
            h  = r["health_pct"]
            hc = "#16a34a" if h >= 70 else ("#d97706" if h >= 50 else "#dc2626")
            disease    = r.get("disease", "None")
            is_healthy = disease in ("None", "none", "")

            # Disease / health banner
            disease_class = "disease-good" if is_healthy else "disease-bad"
            icon = "✅" if is_healthy else "⚠️"
            st.markdown(
                f'<div class="result-card {disease_class}">'
                f'{icon} <b>{L["disease"]}:</b> '
                f'<span style="color:{hc}">{disease}</span>'
                f' &nbsp;·&nbsp; <b>{L["health"]}:</b> '
                f'<span class="health-badge" style="background:{hc};color:#fff">{h}%</span>'
                f' &nbsp;·&nbsp; <span class="season-tag">🗓 {r.get("season","")}</span>'
                f'</div>',
                unsafe_allow_html=True
            )

            # Advisory strip
            st.markdown(
                f'<div class="advisory-strip">'
                f'💧 <b>{L["water"]}:</b> {r.get("watering","")} &nbsp;|&nbsp; '
                f'🌿 <b>{L["fert"]}:</b> {r.get("fertilizer","")} &nbsp;|&nbsp; '
                f'🐛 <b>{L["pest"]}:</b> {r.get("pest_alert","")} &nbsp;|&nbsp; '
                f'📅 <b>{L["days"]}:</b> {r.get("days_remaining","?")} days'
                f'</div>',
                unsafe_allow_html=True
            )

            # Metrics row
            st.markdown("<br>", unsafe_allow_html=True)
            c1, c2, c3, c4, c5 = st.columns(5)
            c1.metric("🌱 Crop",   f"{r.get('icon','')} {crop_name}")
            c2.metric(L["stage"],  r.get("stage", "—"))
            c3.metric(L["health"], f"{h}%")
            c4.metric(L["conf"],   f"{r.get('confidence', 0):.0f}%")
            c5.metric(L["zones"],  r.get("zones", "Maharashtra"))

            if r.get("observation"):
                st.info(f"🔍 **{L['obs']}:** {r['observation']}")

    elif analyze_clicked and not uploaded:
        st.warning("Please upload a photo first.")

    st.markdown(
        '<p style="color:#94a3b8;font-size:12px;margin-top:32px">'
        f'Smart Crop Advisory System · Maharashtra · Claude Vision AI</p>',
        unsafe_allow_html=True
    )

# ══ LOCATION TAB ════════════════════════════════════════════════════════════
with tab_loc:
    st.subheader("📍 Location-Based Advisory — Pune District")
    st.info("Select your taluka and crop to get advisory based on local conditions.")

    col1, col2 = st.columns(2)
    with col1:
        district = st.selectbox("District", ["Pune"])
        taluka = st.selectbox("Taluka", [
            "Baramati", "Indapur", "Shirur", "Haveli", "Junnar",
            "Ambegaon", "Khed", "Maval", "Purandar", "Bhor", "Mulshi", "Velhe"
        ])
    with col2:
        crop = st.selectbox("Your Crop", list(ALL_ADVISORIES.keys()))
        area_acres = st.number_input("Farm Area (acres)", min_value=0.5, max_value=500.0, value=5.0, step=0.5)

    if st.button("🌦 Get Advisory", type="primary"):
        w, f, p, days = ALL_ADVISORIES[crop]
        st.markdown("---")
        st.markdown(f"### {crop} Advisory for {taluka}, Pune")
        c1, c2, c3 = st.columns(3)
        c1.metric("💧 Watering",      w)
        c2.metric("🌿 Fertilizer",    f)
        c3.metric("📅 Days to Harvest", days)
        st.warning(f"🐛 **Pest Alert:** {p}")
        lo = int(area_acres * 10)
        hi = int(area_acres * 18)
        st.success(
            f"✅ Estimated yield for {area_acres} acres: "
            f"**{lo} to {hi} quintals** (based on Pune averages)"
        )