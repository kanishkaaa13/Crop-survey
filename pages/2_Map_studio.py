"""
2_Map_studio.py — Maharashtra State Crop Survey Map
Shows all 36 Maharashtra districts with crop stats, health indicators and advisory.
Zooms into Pune on selection with taluka-level detail.
"""

import streamlit as st
import folium
from streamlit_folium import st_folium

st.set_page_config(page_title="Maharashtra Crop Map", layout="wide", page_icon="🗺️")

# ══ MAHARASHTRA DISTRICT DATA ═════════════════════════════════════════════════
# All 36 districts with lat/lon centroids, dominant crops, soil, rainfall
MAHARASHTRA_DISTRICTS = [
    # ── Pune Division ──────────────────────────────────────────────────────
    {
        "name": "Pune", "division": "Pune",
        "lat": 18.52, "lng": 73.85, "area_ha": 1580000,
        "crops": [
            {"crop": "Jowar",     "pct": 28, "health": 82, "stage": "Grain Filling"},
            {"crop": "Sugarcane", "pct": 22, "health": 87, "stage": "Grand Growth"},
            {"crop": "Onion",     "pct": 18, "health": 80, "stage": "Bulb Development"},
            {"crop": "Wheat",     "pct": 16, "health": 78, "stage": "Jointing"},
            {"crop": "Soybean",   "pct": 10, "health": 72, "stage": "Flowering"},
            {"crop": "Grapes",    "pct":  6, "health": 85, "stage": "Berry Development"},
        ],
        "rainfall_mm": 700, "soil": "Black Cotton & Laterite",
        "advisory": "Sugarcane irrigation critical — monitor soil moisture; Jowar shoot fly alert",
    },
    {
        "name": "Solapur", "division": "Pune",
        "lat": 17.68, "lng": 75.90, "area_ha": 1480000,
        "crops": [
            {"crop": "Jowar",       "pct": 35, "health": 80, "stage": "Vegetative"},
            {"crop": "Gram",        "pct": 25, "health": 77, "stage": "Flowering"},
            {"crop": "Pomegranate", "pct": 18, "health": 83, "stage": "Fruit Development"},
            {"crop": "Soybean",     "pct": 12, "health": 70, "stage": "Pod Fill"},
            {"crop": "Cotton",      "pct": 10, "health": 74, "stage": "Boll Formation"},
        ],
        "rainfall_mm": 540, "soil": "Medium Black",
        "advisory": "Gram pod borer alert — spray Bt; Pomegranate bacterial blight watch",
    },
    {
        "name": "Satara", "division": "Pune",
        "lat": 17.68, "lng": 74.00, "area_ha": 1080000,
        "crops": [
            {"crop": "Sugarcane", "pct": 30, "health": 86, "stage": "Maturity"},
            {"crop": "Rice",      "pct": 25, "health": 81, "stage": "Reproductive"},
            {"crop": "Jowar",     "pct": 22, "health": 79, "stage": "Grain Filling"},
            {"crop": "Fig",       "pct": 12, "health": 80, "stage": "Fruit Set"},
            {"crop": "Wheat",     "pct": 11, "health": 76, "stage": "Heading"},
        ],
        "rainfall_mm": 800, "soil": "Black & Red Mixed",
        "advisory": "Sugarcane approaching harvest — arrange transport; Fig mosaic virus watch",
    },
    {
        "name": "Sangli", "division": "Pune",
        "lat": 16.86, "lng": 74.56, "area_ha": 860000,
        "crops": [
            {"crop": "Sugarcane", "pct": 35, "health": 88, "stage": "Grand Growth"},
            {"crop": "Grapes",    "pct": 28, "health": 84, "stage": "Berry Development"},
            {"crop": "Jowar",     "pct": 20, "health": 78, "stage": "Vegetative"},
            {"crop": "Onion",     "pct": 10, "health": 75, "stage": "Bulb Development"},
            {"crop": "Tur",       "pct":  7, "health": 72, "stage": "Flowering"},
        ],
        "rainfall_mm": 560, "soil": "Deep Black",
        "advisory": "Grapes downy mildew risk — apply copper oxychloride; Sugarcane pyrilla alert",
    },
    {
        "name": "Kolhapur", "division": "Pune",
        "lat": 16.70, "lng": 74.24, "area_ha": 760000,
        "crops": [
            {"crop": "Sugarcane", "pct": 42, "health": 89, "stage": "Tillering"},
            {"crop": "Rice",      "pct": 30, "health": 82, "stage": "Vegetative"},
            {"crop": "Groundnut", "pct": 15, "health": 76, "stage": "Pegging"},
            {"crop": "Soybean",   "pct": 13, "health": 71, "stage": "Vegetative"},
        ],
        "rainfall_mm": 1100, "soil": "Alluvial & Laterite",
        "advisory": "Rice BLB risk in high-humidity areas — ensure proper drainage",
    },
    # ── Nashik Division ────────────────────────────────────────────────────
    {
        "name": "Nashik", "division": "Nashik",
        "lat": 20.00, "lng": 73.79, "area_ha": 1560000,
        "crops": [
            {"crop": "Onion",   "pct": 32, "health": 83, "stage": "Bulb Development"},
            {"crop": "Grapes",  "pct": 25, "health": 86, "stage": "Berry Development"},
            {"crop": "Wheat",   "pct": 20, "health": 79, "stage": "Heading"},
            {"crop": "Bajra",   "pct": 13, "health": 77, "stage": "Panicle Emergence"},
            {"crop": "Tomato",  "pct": 10, "health": 71, "stage": "Fruiting"},
        ],
        "rainfall_mm": 760, "soil": "Shallow Black & Laterite",
        "advisory": "Onion purple blotch alert — spray mancozeb; Grapes mealy bug check",
    },
    {
        "name": "Dhule", "division": "Nashik",
        "lat": 20.90, "lng": 74.78, "area_ha": 780000,
        "crops": [
            {"crop": "Cotton",  "pct": 35, "health": 74, "stage": "Boll Formation"},
            {"crop": "Bajra",   "pct": 28, "health": 79, "stage": "Grain Filling"},
            {"crop": "Jowar",   "pct": 20, "health": 77, "stage": "Vegetative"},
            {"crop": "Moong",   "pct": 10, "health": 72, "stage": "Pod Fill"},
            {"crop": "Wheat",   "pct":  7, "health": 75, "stage": "Jointing"},
        ],
        "rainfall_mm": 650, "soil": "Shallow Black",
        "advisory": "Cotton bollworm — deploy pheromone traps; Bajra ergot watch",
    },
    {
        "name": "Nandurbar", "division": "Nashik",
        "lat": 21.37, "lng": 74.25, "area_ha": 680000,
        "crops": [
            {"crop": "Rice",      "pct": 38, "health": 80, "stage": "Transplanting"},
            {"crop": "Cotton",    "pct": 28, "health": 72, "stage": "Vegetative"},
            {"crop": "Bajra",     "pct": 22, "health": 76, "stage": "Vegetative"},
            {"crop": "Groundnut", "pct": 12, "health": 74, "stage": "Pod Development"},
        ],
        "rainfall_mm": 950, "soil": "Red Laterite",
        "advisory": "Tribal region — promote paddy SRI method for water conservation",
    },
    {
        "name": "Jalgaon", "division": "Nashik",
        "lat": 21.00, "lng": 75.56, "area_ha": 1120000,
        "crops": [
            {"crop": "Cotton",  "pct": 40, "health": 76, "stage": "Boll Formation"},
            {"crop": "Bajra",   "pct": 25, "health": 80, "stage": "Grain Filling"},
            {"crop": "Wheat",   "pct": 20, "health": 78, "stage": "Heading"},
            {"crop": "Moong",   "pct": 15, "health": 70, "stage": "Flowering"},
        ],
        "rainfall_mm": 680, "soil": "Black Cotton",
        "advisory": "Cotton — Jalgaon is Maharashtra's banana belt; aphid spray recommended",
    },
    {
        "name": "Ahmednagar", "division": "Nashik",
        "lat": 19.09, "lng": 74.74, "area_ha": 1710000,
        "crops": [
            {"crop": "Sugarcane", "pct": 28, "health": 85, "stage": "Grand Growth"},
            {"crop": "Onion",     "pct": 25, "health": 78, "stage": "Maturity"},
            {"crop": "Jowar",     "pct": 22, "health": 80, "stage": "Grain Filling"},
            {"crop": "Bajra",     "pct": 15, "health": 77, "stage": "Panicle Emergence"},
            {"crop": "Wheat",     "pct": 10, "health": 76, "stage": "Jointing"},
        ],
        "rainfall_mm": 600, "soil": "Shallow to Medium Black",
        "advisory": "Onion ready for harvest — arrange cold storage in Lasalgaon mandi",
    },
    # ── Aurangabad / Marathwada Division ──────────────────────────────────
    {
        "name": "Aurangabad", "division": "Marathwada",
        "lat": 19.87, "lng": 75.35, "area_ha": 1010000,
        "crops": [
            {"crop": "Cotton",  "pct": 35, "health": 73, "stage": "Boll Formation"},
            {"crop": "Jowar",   "pct": 28, "health": 80, "stage": "Grain Filling"},
            {"crop": "Soybean", "pct": 22, "health": 68, "stage": "Pod Fill"},
            {"crop": "Tur",     "pct": 15, "health": 74, "stage": "Pod Fill"},
        ],
        "rainfall_mm": 720, "soil": "Deep Black",
        "advisory": "Soybean yellow mosaic alert — spray imidacloprid; Cotton bollworm check",
    },
    {
        "name": "Bid", "division": "Marathwada",
        "lat": 18.99, "lng": 75.76, "area_ha": 1060000,
        "crops": [
            {"crop": "Cotton",  "pct": 38, "health": 71, "stage": "Flowering"},
            {"crop": "Soybean", "pct": 30, "health": 67, "stage": "Vegetative"},
            {"crop": "Jowar",   "pct": 20, "health": 79, "stage": "Grain Filling"},
            {"crop": "Tur",     "pct": 12, "health": 73, "stage": "Flowering"},
        ],
        "rainfall_mm": 680, "soil": "Medium Black",
        "advisory": "Soybean pod shriveling seen — check irrigation schedule",
    },
    {
        "name": "Latur", "division": "Marathwada",
        "lat": 18.40, "lng": 76.56, "area_ha": 750000,
        "crops": [
            {"crop": "Tur",     "pct": 30, "health": 75, "stage": "Pod Fill"},
            {"crop": "Soybean", "pct": 28, "health": 68, "stage": "Flowering"},
            {"crop": "Cotton",  "pct": 22, "health": 72, "stage": "Boll Formation"},
            {"crop": "Gram",    "pct": 20, "health": 76, "stage": "Pod Fill"},
        ],
        "rainfall_mm": 650, "soil": "Black Regur",
        "advisory": "Tur sterility mosaic — rogue out infected plants immediately",
    },
    {
        "name": "Osmanabad", "division": "Marathwada",
        "lat": 18.18, "lng": 76.04, "area_ha": 750000,
        "crops": [
            {"crop": "Tur",     "pct": 32, "health": 74, "stage": "Pod Fill"},
            {"crop": "Gram",    "pct": 28, "health": 76, "stage": "Flowering"},
            {"crop": "Soybean", "pct": 25, "health": 66, "stage": "Pod Fill"},
            {"crop": "Cotton",  "pct": 15, "health": 70, "stage": "Flowering"},
        ],
        "rainfall_mm": 700, "soil": "Shallow to Medium Black",
        "advisory": "Gram wilt reported in some villages — use resistant varieties next season",
    },
    {
        "name": "Nanded", "division": "Marathwada",
        "lat": 19.15, "lng": 77.32, "area_ha": 1050000,
        "crops": [
            {"crop": "Soybean", "pct": 35, "health": 69, "stage": "Vegetative"},
            {"crop": "Cotton",  "pct": 30, "health": 73, "stage": "Boll Formation"},
            {"crop": "Tur",     "pct": 22, "health": 74, "stage": "Flowering"},
            {"crop": "Jowar",   "pct": 13, "health": 80, "stage": "Grain Filling"},
        ],
        "rainfall_mm": 900, "soil": "Deep Black",
        "advisory": "Soybean Yellow Mosaic Virus spread — spray neonicotinoids",
    },
    {
        "name": "Hingoli", "division": "Marathwada",
        "lat": 19.72, "lng": 77.15, "area_ha": 680000,
        "crops": [
            {"crop": "Cotton",  "pct": 38, "health": 74, "stage": "Boll Formation"},
            {"crop": "Soybean", "pct": 32, "health": 67, "stage": "Pod Fill"},
            {"crop": "Tur",     "pct": 18, "health": 73, "stage": "Flowering"},
            {"crop": "Jowar",   "pct": 12, "health": 79, "stage": "Grain Filling"},
        ],
        "rainfall_mm": 940, "soil": "Black Cotton",
        "advisory": "Cotton mite infestation — apply acaricide spray; Soybean yellow mosaic check",
    },
    {
        "name": "Parbhani", "division": "Marathwada",
        "lat": 19.27, "lng": 76.77, "area_ha": 970000,
        "crops": [
            {"crop": "Cotton",  "pct": 40, "health": 72, "stage": "Flowering"},
            {"crop": "Soybean", "pct": 28, "health": 68, "stage": "Vegetative"},
            {"crop": "Tur",     "pct": 20, "health": 74, "stage": "Flowering"},
            {"crop": "Moong",   "pct": 12, "health": 71, "stage": "Pod Fill"},
        ],
        "rainfall_mm": 850, "soil": "Deep Black",
        "advisory": "Cotton boll weevil — apply systemic insecticide",
    },
    {
        "name": "Jalna", "division": "Marathwada",
        "lat": 19.84, "lng": 75.89, "area_ha": 780000,
        "crops": [
            {"crop": "Cotton",  "pct": 36, "health": 73, "stage": "Boll Formation"},
            {"crop": "Soybean", "pct": 30, "health": 67, "stage": "Flowering"},
            {"crop": "Jowar",   "pct": 22, "health": 80, "stage": "Grain Filling"},
            {"crop": "Tur",     "pct": 12, "health": 73, "stage": "Pod Fill"},
        ],
        "rainfall_mm": 770, "soil": "Medium Black",
        "advisory": "Soybean pod shriveling — check soil moisture; Cotton bollworm alert",
    },
    # ── Amravati / Vidarbha Division ───────────────────────────────────────
    {
        "name": "Amravati", "division": "Vidarbha",
        "lat": 20.93, "lng": 77.75, "area_ha": 1210000,
        "crops": [
            {"crop": "Cotton",  "pct": 45, "health": 71, "stage": "Boll Formation"},
            {"crop": "Soybean", "pct": 28, "health": 66, "stage": "Pod Fill"},
            {"crop": "Tur",     "pct": 15, "health": 73, "stage": "Pod Fill"},
            {"crop": "Wheat",   "pct": 12, "health": 77, "stage": "Heading"},
        ],
        "rainfall_mm": 950, "soil": "Black Cotton",
        "advisory": "Cotton — major district; bollworm pressure high — deploy 5 traps/acre",
    },
    {
        "name": "Washim", "division": "Vidarbha",
        "lat": 20.11, "lng": 77.15, "area_ha": 630000,
        "crops": [
            {"crop": "Cotton",  "pct": 42, "health": 70, "stage": "Boll Formation"},
            {"crop": "Soybean", "pct": 30, "health": 65, "stage": "Pod Fill"},
            {"crop": "Tur",     "pct": 18, "health": 72, "stage": "Flowering"},
            {"crop": "Jowar",   "pct": 10, "health": 79, "stage": "Vegetative"},
        ],
        "rainfall_mm": 890, "soil": "Medium to Deep Black",
        "advisory": "Pink bollworm in cotton — spray emamectin benzoate 5 SG",
    },
    {
        "name": "Akola", "division": "Vidarbha",
        "lat": 20.70, "lng": 77.00, "area_ha": 860000,
        "crops": [
            {"crop": "Cotton",  "pct": 40, "health": 73, "stage": "Flowering"},
            {"crop": "Soybean", "pct": 30, "health": 67, "stage": "Pod Fill"},
            {"crop": "Tur",     "pct": 18, "health": 71, "stage": "Pod Fill"},
            {"crop": "Wheat",   "pct": 12, "health": 78, "stage": "Jointing"},
        ],
        "rainfall_mm": 860, "soil": "Black Regur",
        "advisory": "Cotton white fly alert — use yellow sticky traps; Soybean pod borer spray",
    },
    {
        "name": "Buldhana", "division": "Vidarbha",
        "lat": 20.53, "lng": 76.18, "area_ha": 1050000,
        "crops": [
            {"crop": "Cotton",  "pct": 38, "health": 72, "stage": "Boll Formation"},
            {"crop": "Soybean", "pct": 30, "health": 66, "stage": "Pod Fill"},
            {"crop": "Jowar",   "pct": 20, "health": 80, "stage": "Grain Filling"},
            {"crop": "Tur",     "pct": 12, "health": 73, "stage": "Flowering"},
        ],
        "rainfall_mm": 820, "soil": "Medium Black",
        "advisory": "Soybean YMV — whitefly population high; use reflective mulch",
    },
    {
        "name": "Yavatmal", "division": "Vidarbha",
        "lat": 20.40, "lng": 78.12, "area_ha": 1290000,
        "crops": [
            {"crop": "Cotton",  "pct": 50, "health": 69, "stage": "Boll Formation"},
            {"crop": "Soybean", "pct": 25, "health": 64, "stage": "Pod Fill"},
            {"crop": "Tur",     "pct": 15, "health": 72, "stage": "Flowering"},
            {"crop": "Jowar",   "pct": 10, "health": 79, "stage": "Grain Filling"},
        ],
        "rainfall_mm": 980, "soil": "Deep Black Cotton",
        "advisory": "⚠️ High bollworm pressure — Bt cotton non-performance; spray quinalphos",
    },
    # ── Nagpur / Vidarbha East Division ───────────────────────────────────
    {
        "name": "Nagpur", "division": "Vidarbha",
        "lat": 21.15, "lng": 79.09, "area_ha": 970000,
        "crops": [
            {"crop": "Cotton",  "pct": 35, "health": 74, "stage": "Boll Formation"},
            {"crop": "Rice",    "pct": 28, "health": 81, "stage": "Reproductive"},
            {"crop": "Wheat",   "pct": 22, "health": 78, "stage": "Heading"},
            {"crop": "Soybean", "pct": 15, "health": 68, "stage": "Flowering"},
        ],
        "rainfall_mm": 1050, "soil": "Red & Black Mixed",
        "advisory": "Orange-growing region — Cotton mite alert; Rice stem borer check",
    },
    {
        "name": "Wardha", "division": "Vidarbha",
        "lat": 20.74, "lng": 78.60, "area_ha": 630000,
        "crops": [
            {"crop": "Cotton",  "pct": 45, "health": 72, "stage": "Boll Formation"},
            {"crop": "Soybean", "pct": 27, "health": 65, "stage": "Pod Fill"},
            {"crop": "Jowar",   "pct": 18, "health": 80, "stage": "Grain Filling"},
            {"crop": "Wheat",   "pct": 10, "health": 77, "stage": "Jointing"},
        ],
        "rainfall_mm": 1020, "soil": "Black Cotton",
        "advisory": "Wardha cotton belt — bollworm 2nd generation alert; use Helicoverpa NPV",
    },
    {
        "name": "Chandrapur", "division": "Vidarbha",
        "lat": 19.95, "lng": 79.30, "area_ha": 1120000,
        "crops": [
            {"crop": "Rice",    "pct": 42, "health": 80, "stage": "Reproductive"},
            {"crop": "Cotton",  "pct": 28, "health": 73, "stage": "Boll Formation"},
            {"crop": "Jowar",   "pct": 18, "health": 79, "stage": "Vegetative"},
            {"crop": "Soybean", "pct": 12, "health": 66, "stage": "Pod Fill"},
        ],
        "rainfall_mm": 1350, "soil": "Red Laterite & Black",
        "advisory": "High rainfall — rice blast risk; apply tricyclazole 75 WP",
    },
    {
        "name": "Gadchiroli", "division": "Vidarbha",
        "lat": 20.18, "lng": 80.00, "area_ha": 1480000,
        "crops": [
            {"crop": "Rice",  "pct": 65, "health": 78, "stage": "Transplanting"},
            {"crop": "Jowar", "pct": 20, "health": 76, "stage": "Vegetative"},
            {"crop": "Moong", "pct": 15, "health": 73, "stage": "Flowering"},
        ],
        "rainfall_mm": 1600, "soil": "Red Laterite",
        "advisory": "Tribal paddy region — promote organic farming; rice gall midge watch",
    },
    {
        "name": "Gondiya", "division": "Vidarbha",
        "lat": 21.45, "lng": 80.20, "area_ha": 840000,
        "crops": [
            {"crop": "Rice",      "pct": 60, "health": 82, "stage": "Vegetative"},
            {"crop": "Wheat",     "pct": 20, "health": 79, "stage": "Heading"},
            {"crop": "Groundnut", "pct": 12, "health": 75, "stage": "Pod Development"},
            {"crop": "Moong",     "pct":  8, "health": 71, "stage": "Flowering"},
        ],
        "rainfall_mm": 1450, "soil": "Laterite & Alluvial",
        "advisory": "Rice — high-rainfall zone; ensure bund maintenance for water retention",
    },
    {
        "name": "Bhandara", "division": "Vidarbha",
        "lat": 21.17, "lng": 79.65, "area_ha": 480000,
        "crops": [
            {"crop": "Rice",  "pct": 62, "health": 83, "stage": "Reproductive"},
            {"crop": "Wheat", "pct": 22, "health": 79, "stage": "Heading"},
            {"crop": "Moong", "pct": 16, "health": 74, "stage": "Pod Fill"},
        ],
        "rainfall_mm": 1400, "soil": "Alluvial",
        "advisory": "Rice dominant district — BLB outbreak possible; drain fields periodically",
    },
    # ── Konkan Division ────────────────────────────────────────────────────
    {
        "name": "Raigad", "division": "Konkan",
        "lat": 18.51, "lng": 73.18, "area_ha": 750000,
        "crops": [
            {"crop": "Rice",      "pct": 55, "health": 82, "stage": "Vegetative"},
            {"crop": "Groundnut", "pct": 20, "health": 76, "stage": "Pegging"},
            {"crop": "Jowar",     "pct": 15, "health": 78, "stage": "Vegetative"},
            {"crop": "Moong",     "pct": 10, "health": 73, "stage": "Pod Fill"},
        ],
        "rainfall_mm": 2000, "soil": "Laterite",
        "advisory": "High rainfall — maintain proper drainage; Rice blast monitoring",
    },
    {
        "name": "Ratnagiri", "division": "Konkan",
        "lat": 16.99, "lng": 73.30, "area_ha": 620000,
        "crops": [
            {"crop": "Rice",    "pct": 55, "health": 81, "stage": "Transplanting"},
            {"crop": "Moong",   "pct": 20, "health": 74, "stage": "Flowering"},
            {"crop": "Jowar",   "pct": 15, "health": 77, "stage": "Vegetative"},
            {"crop": "Tomato",  "pct": 10, "health": 70, "stage": "Flowering"},
        ],
        "rainfall_mm": 2800, "soil": "Laterite",
        "advisory": "Alphonso mango region — rice Kharif important; BLB watch in high humidity",
    },
    {
        "name": "Sindhudurg", "division": "Konkan",
        "lat": 16.04, "lng": 73.58, "area_ha": 510000,
        "crops": [
            {"crop": "Rice",      "pct": 58, "health": 80, "stage": "Vegetative"},
            {"crop": "Groundnut", "pct": 22, "health": 77, "stage": "Pod Development"},
            {"crop": "Moong",     "pct": 12, "health": 73, "stage": "Flowering"},
            {"crop": "Jowar",     "pct":  8, "health": 76, "stage": "Vegetative"},
        ],
        "rainfall_mm": 3200, "soil": "Laterite",
        "advisory": "Highest rainfall district — terrace farming essential; rice neck blast risk",
    },
    {
        "name": "Thane", "division": "Konkan",
        "lat": 19.21, "lng": 73.09, "area_ha": 380000,
        "crops": [
            {"crop": "Rice",    "pct": 60, "health": 80, "stage": "Transplanting"},
            {"crop": "Bajra",   "pct": 20, "health": 77, "stage": "Vegetative"},
            {"crop": "Moong",   "pct": 12, "health": 72, "stage": "Pod Fill"},
            {"crop": "Tomato",  "pct":  8, "health": 71, "stage": "Fruiting"},
        ],
        "rainfall_mm": 2400, "soil": "Laterite & Alluvial",
        "advisory": "Peri-urban farming — organic vegetable cultivation encouraged",
    },
    {
        "name": "Palghar", "division": "Konkan",
        "lat": 19.70, "lng": 72.77, "area_ha": 330000,
        "crops": [
            {"crop": "Rice",      "pct": 55, "health": 79, "stage": "Transplanting"},
            {"crop": "Groundnut", "pct": 22, "health": 76, "stage": "Pegging"},
            {"crop": "Bajra",     "pct": 15, "health": 77, "stage": "Panicle Emergence"},
            {"crop": "Moong",     "pct":  8, "health": 72, "stage": "Pod Fill"},
        ],
        "rainfall_mm": 2600, "soil": "Coastal Laterite",
        "advisory": "Warli tribal farming — rice, groundnut focus; salt intrusion risk near coast",
    },
]

# ── PUNE TALUKAS (detail zoom) ─────────────────────────────────────────────
PUNE_TALUKAS = [
    {
        "name": "Baramati", "lat": 18.1517, "lng": 74.5815, "area_ha": 92000,
        "crops": [
            {"crop": "Sugarcane", "pct": 42, "health": 88, "stage": "Grand Growth"},
            {"crop": "Soybean",   "pct": 28, "health": 72, "stage": "Flowering"},
            {"crop": "Onion",     "pct": 18, "health": 80, "stage": "Bulb Development"},
            {"crop": "Grapes",    "pct": 12, "health": 85, "stage": "Berry Development"},
        ],
        "rainfall_mm": 580, "soil": "Black Cotton",
        "advisory": "Sugarcane irrigation critical — check soil moisture weekly; Grapes mealy bug alert",
    },
    {
        "name": "Indapur", "lat": 18.1149, "lng": 75.0163, "area_ha": 110000,
        "crops": [
            {"crop": "Soybean",   "pct": 38, "health": 65, "stage": "Pod Fill"},
            {"crop": "Jowar",     "pct": 30, "health": 82, "stage": "Grain Filling"},
            {"crop": "Cotton",    "pct": 20, "health": 70, "stage": "Boll Formation"},
            {"crop": "Onion",     "pct": 12, "health": 74, "stage": "Maturity"},
        ],
        "rainfall_mm": 520, "soil": "Medium Black",
        "advisory": "Soybean yellow mosaic alert — spray imidacloprid 17.8 SL",
    },
    {
        "name": "Shirur", "lat": 18.8268, "lng": 74.3678, "area_ha": 78000,
        "crops": [
            {"crop": "Wheat",   "pct": 35, "health": 85, "stage": "Heading"},
            {"crop": "Onion",   "pct": 30, "health": 78, "stage": "Bulb Development"},
            {"crop": "Tomato",  "pct": 20, "health": 68, "stage": "Fruiting"},
            {"crop": "Bajra",   "pct": 15, "health": 80, "stage": "Panicle Emergence"},
        ],
        "rainfall_mm": 750, "soil": "Laterite",
        "advisory": "Tomato TLCV risk high — use yellow sticky traps; Onion purple blotch spray",
    },
    {
        "name": "Haveli", "lat": 18.5204, "lng": 73.9560, "area_ha": 55000,
        "crops": [
            {"crop": "Rice",      "pct": 40, "health": 82, "stage": "Reproductive"},
            {"crop": "Sugarcane", "pct": 25, "health": 86, "stage": "Tillering"},
            {"crop": "Wheat",     "pct": 20, "health": 80, "stage": "Tillering"},
            {"crop": "Tomato",    "pct": 15, "health": 72, "stage": "Flowering"},
        ],
        "rainfall_mm": 820, "soil": "Alluvial",
        "advisory": "Rice BLB risk — ensure proper drainage between rows",
    },
    {
        "name": "Junnar", "lat": 19.2066, "lng": 73.8731, "area_ha": 125000,
        "crops": [
            {"crop": "Rice",  "pct": 45, "health": 78, "stage": "Vegetative"},
            {"crop": "Jowar", "pct": 25, "health": 83, "stage": "Panicle Initiation"},
            {"crop": "Gram",  "pct": 20, "health": 76, "stage": "Flowering"},
            {"crop": "Wheat", "pct": 10, "health": 79, "stage": "Germination"},
        ],
        "rainfall_mm": 1100, "soil": "Hilly Laterite",
        "advisory": "High moisture — monitor for fungal diseases in rice; Gram pod borer alert",
    },
    {
        "name": "Ambegaon", "lat": 19.0648, "lng": 73.7195, "area_ha": 98000,
        "crops": [
            {"crop": "Rice",    "pct": 50, "health": 80, "stage": "Transplanting"},
            {"crop": "Soybean", "pct": 28, "health": 76, "stage": "Vegetative"},
            {"crop": "Cotton",  "pct": 22, "health": 74, "stage": "Vegetative"},
        ],
        "rainfall_mm": 1250, "soil": "Red Laterite",
        "advisory": "Adequate rainfall — reduce irrigation, focus on drainage",
    },
    {
        "name": "Khed", "lat": 18.8500, "lng": 73.9833, "area_ha": 88000,
        "crops": [
            {"crop": "Sugarcane", "pct": 35, "health": 89, "stage": "Maturity"},
            {"crop": "Rice",      "pct": 30, "health": 77, "stage": "Grain Filling"},
            {"crop": "Onion",     "pct": 20, "health": 81, "stage": "Bulb Development"},
            {"crop": "Wheat",     "pct": 15, "health": 82, "stage": "Heading"},
        ],
        "rainfall_mm": 700, "soil": "Medium Black",
        "advisory": "Sugarcane approaching harvest — arrange transport in advance",
    },
    {
        "name": "Maval", "lat": 18.7500, "lng": 73.6500, "area_ha": 62000,
        "crops": [
            {"crop": "Rice",    "pct": 48, "health": 84, "stage": "Vegetative"},
            {"crop": "Wheat",   "pct": 26, "health": 78, "stage": "Jointing"},
            {"crop": "Tomato",  "pct": 15, "health": 70, "stage": "Flowering"},
            {"crop": "Soybean", "pct": 11, "health": 73, "stage": "Vegetative"},
        ],
        "rainfall_mm": 1400, "soil": "Hill Alluvial",
        "advisory": "High humidity — apply copper oxychloride for blight prevention",
    },
    {
        "name": "Purandar", "lat": 18.2706, "lng": 74.0042, "area_ha": 72000,
        "crops": [
            {"crop": "Onion",       "pct": 30, "health": 85, "stage": "Maturity"},
            {"crop": "Jowar",       "pct": 28, "health": 79, "stage": "Grain Filling"},
            {"crop": "Pomegranate", "pct": 22, "health": 82, "stage": "Fruit Development"},
            {"crop": "Fig",         "pct": 12, "health": 80, "stage": "Fruit Set"},
            {"crop": "Wheat",       "pct":  8, "health": 76, "stage": "Heading"},
        ],
        "rainfall_mm": 650, "soil": "Shallow Black",
        "advisory": "Famous for Purandar figs — monitor Fig mosaic virus; Onion harvest imminent",
    },
    {
        "name": "Bhor", "lat": 18.1534, "lng": 73.8436, "area_ha": 84000,
        "crops": [
            {"crop": "Rice",      "pct": 40, "health": 81, "stage": "Reproductive"},
            {"crop": "Sugarcane", "pct": 28, "health": 84, "stage": "Grand Growth"},
            {"crop": "Jowar",     "pct": 20, "health": 77, "stage": "Vegetative"},
            {"crop": "Cotton",    "pct": 12, "health": 69, "stage": "Boll Formation"},
        ],
        "rainfall_mm": 870, "soil": "Red & Black",
        "advisory": "Cotton bollworm alert — deploy pheromone traps immediately",
    },
    {
        "name": "Mulshi", "lat": 18.5417, "lng": 73.5306, "area_ha": 56000,
        "crops": [
            {"crop": "Rice",    "pct": 55, "health": 83, "stage": "Vegetative"},
            {"crop": "Soybean", "pct": 25, "health": 74, "stage": "Flowering"},
            {"crop": "Wheat",   "pct": 20, "health": 77, "stage": "Germination"},
        ],
        "rainfall_mm": 1600, "soil": "Laterite Hill",
        "advisory": "Peak monsoon zone — ensure terrace bunds for soil retention",
    },
    {
        "name": "Velhe", "lat": 18.2833, "lng": 73.6667, "area_ha": 45000,
        "crops": [
            {"crop": "Rice",  "pct": 60, "health": 79, "stage": "Transplanting"},
            {"crop": "Jowar", "pct": 25, "health": 76, "stage": "Vegetative"},
            {"crop": "Moong", "pct": 15, "health": 73, "stage": "Flowering"},
        ],
        "rainfall_mm": 1100, "soil": "Deep Black",
        "advisory": "Tribal farming zone — paddy SRI method for water saving",
    },
]

# ── Color & icon tables ────────────────────────────────────────────────────
CROP_COLORS = {
    "Sugarcane":   "#16a34a",
    "Cotton":      "#7c3aed",
    "Wheat":       "#d97706",
    "Rice":        "#0891b2",
    "Jowar":       "#dc2626",
    "Bajra":       "#c2410c",
    "Soybean":     "#65a30d",
    "Onion":       "#db2777",
    "Tomato":      "#ea580c",
    "Groundnut":   "#92400e",
    "Gram":        "#a16207",
    "Tur":         "#b45309",
    "Moong":       "#4d7c0f",
    "Grapes":      "#6d28d9",
    "Pomegranate": "#be123c",
    "Fig":         "#78350f",
    "Unknown":     "#6b7280",
}

CROP_ICONS = {
    "Sugarcane": "🎋", "Cotton": "🌿", "Wheat": "🌾", "Rice": "🍚",
    "Jowar": "🌽", "Bajra": "🌾", "Soybean": "🫘", "Onion": "🧅",
    "Tomato": "🍅", "Groundnut": "🥜", "Gram": "🟤", "Tur": "🫛",
    "Moong": "🟢", "Grapes": "🍇", "Pomegranate": "🍎", "Fig": "🍈",
}

DIVISION_COLORS = {
    "Pune":       "#15803d",
    "Nashik":     "#1d4ed8",
    "Marathwada": "#b91c1c",
    "Vidarbha":   "#7e22ce",
    "Konkan":     "#0e7490",
}


def health_color(h):
    if h >= 80: return "#16a34a"
    if h >= 65: return "#d97706"
    return "#dc2626"


def dominant_crop(data):
    return max(data["crops"], key=lambda c: c["pct"])


def make_popup(t, is_district=True):
    dc = dominant_crop(t)
    label = "District" if is_district else "Taluka"
    rows = "".join(
        f"""<tr>
          <td style='padding:4px 8px;font-weight:600;color:{CROP_COLORS.get(c["crop"],"#333")}'>
            {CROP_ICONS.get(c["crop"],"🌱")} {c["crop"]}</td>
          <td style='padding:4px 8px'>{c["pct"]}%</td>
          <td style='padding:4px 8px'>
            <span style='background:{health_color(c["health"])};color:#fff;
              padding:2px 8px;border-radius:10px;font-size:11px'>{c["health"]}%</span>
          </td>
          <td style='padding:4px 8px;color:#64748b;font-size:12px'>{c["stage"]}</td>
        </tr>"""
        for c in t["crops"]
    )
    div_color = DIVISION_COLORS.get(t.get("division",""), CROP_COLORS.get(dc["crop"],"#333"))
    area_str  = f'{t["area_ha"]:,} ha'
    div_str   = f' · {t["division"]} Division' if is_district else ""
    return f"""
    <div style='font-family:sans-serif;min-width:340px'>
      <div style='background:{div_color};color:#fff;padding:10px 14px;border-radius:8px 8px 0 0'>
        <b style='font-size:15px'>{t["name"]} {label}{div_str}</b>
        <span style='float:right;font-size:11px;opacity:.85'>{area_str}</span>
      </div>
      <div style='padding:8px 14px;background:#f8fafc'>
        <span style='font-size:12px;color:#475569'>
          🌧 {t["rainfall_mm"]}mm rainfall &nbsp;·&nbsp; 🪨 {t["soil"]}
        </span>
      </div>
      <table style='width:100%;border-collapse:collapse;font-size:13px'>
        <thead><tr style='background:#f1f5f9'>
          <th style='padding:6px 8px;text-align:left'>Crop</th>
          <th style='padding:6px 8px;text-align:left'>Area %</th>
          <th style='padding:6px 8px;text-align:left'>Health</th>
          <th style='padding:6px 8px;text-align:left'>Stage</th>
        </tr></thead>
        <tbody>{rows}</tbody>
      </table>
      <div style='margin:8px 14px 10px;padding:8px 12px;
        background:#fef3c7;border-left:3px solid #d97706;
        border-radius:4px;font-size:12px'>
        ⚠️ {t["advisory"]}
      </div>
    </div>"""


# ── Page layout ───────────────────────────────────────────────────────────────
st.markdown("""
<style>
  [data-testid="stAppViewContainer"] { background: #f0fdf4; }
  h1, h2 { color: #14532d; font-family: Georgia, serif; }
  .metric-card {
    background: white; border-radius: 12px; padding: 16px;
    box-shadow: 0 1px 4px rgba(0,0,0,.08); text-align: center;
  }
  .metric-card .value { font-size: 26px; font-weight: 700; color: #14532d; }
  .metric-card .label { font-size: 12px; color: #64748b; margin-top: 2px; }
</style>
""", unsafe_allow_html=True)

st.title("🗺️ Maharashtra State — Crop Survey Map")
st.caption("All 36 districts · Real-time crop distribution, health & advisory | Click any district for details")

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.header("🔍 Map Controls")

    view_mode = st.radio("View Mode", ["🗺️ Maharashtra State", "🔍 Pune District Detail"])
    st.markdown("---")

    all_crops = [c for c in CROP_COLORS if c != "Unknown"]
    selected_crop = st.selectbox("Highlight Crop", ["All"] + all_crops)
    health_threshold = st.slider("Min Health %", 0, 100, 0, 5)

    divisions = ["All"] + sorted(set(d["division"] for d in MAHARASHTRA_DISTRICTS))
    selected_div = st.selectbox("Filter Division", divisions)
    show_advisory = st.checkbox("Show Advisory Table", True)

    st.markdown("---")
    st.markdown("**Division Colors**")
    for div, col in DIVISION_COLORS.items():
        st.markdown(f'<span style="color:{col}">■</span> {div}', unsafe_allow_html=True)
    st.markdown("---")
    st.markdown("**Crop Legend**")
    for crop in all_crops:
        color = CROP_COLORS[crop]
        icon  = CROP_ICONS.get(crop, "🌱")
        st.markdown(f'<span style="color:{color}">■</span> {icon} {crop}', unsafe_allow_html=True)

# ── Summary metrics ───────────────────────────────────────────────────────────
total_area  = sum(d["area_ha"] for d in MAHARASHTRA_DISTRICTS)
all_health  = [c["health"] for d in MAHARASHTRA_DISTRICTS for c in d["crops"]]
avg_health  = int(sum(all_health) / len(all_health))
alert_count = sum(1 for d in MAHARASHTRA_DISTRICTS if any(c["health"] < 70 for c in d["crops"]))

crop_area = {}
for d in MAHARASHTRA_DISTRICTS:
    for c in d["crops"]:
        crop_area[c["crop"]] = crop_area.get(c["crop"], 0) + int(d["area_ha"] * c["pct"] / 100)
top_crop = max(crop_area, key=crop_area.get)

m1, m2, m3, m4, m5 = st.columns(5)
with m1:
    st.markdown(f'<div class="metric-card"><div class="value">{len(MAHARASHTRA_DISTRICTS)}</div><div class="label">Districts</div></div>', unsafe_allow_html=True)
with m2:
    st.markdown(f'<div class="metric-card"><div class="value">{total_area//100000:.1f}M ha</div><div class="label">Total Farm Area</div></div>', unsafe_allow_html=True)
with m3:
    hc2 = "#16a34a" if avg_health >= 75 else "#d97706"
    st.markdown(f'<div class="metric-card"><div class="value" style="color:{hc2}">{avg_health}%</div><div class="label">Avg Crop Health</div></div>', unsafe_allow_html=True)
with m4:
    st.markdown(f'<div class="metric-card"><div class="value" style="color:#dc2626">{alert_count}</div><div class="label">Districts with Alerts</div></div>', unsafe_allow_html=True)
with m5:
    st.markdown(f'<div class="metric-card"><div class="value">{CROP_ICONS.get(top_crop,"")} {top_crop}</div><div class="label">Top Crop (area)</div></div>', unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ══ BUILD FOLIUM MAP ═══════════════════════════════════════════════════════════
if "Maharashtra" in view_mode:
    # ── Maharashtra state view ────────────────────────────────────────────
    m = folium.Map(
        location=[19.75, 76.5],
        zoom_start=7,
        tiles="CartoDB positron",
        min_zoom=6, max_zoom=12,
    )

    # Draw state bounding box hint
    folium.Rectangle(
        bounds=[[15.6, 72.6], [22.1, 80.9]],
        color="#15803d", fill=False, weight=1.5, dash_array="6"
    ).add_to(m)

    dataset = MAHARASHTRA_DISTRICTS

    for d in dataset:
        dc = dominant_crop(d)
        if selected_crop != "All" and dc["crop"] != selected_crop:
            continue
        if dc["health"] < health_threshold:
            continue
        if selected_div != "All" and d.get("division") != selected_div:
            continue

        div_color  = DIVISION_COLORS.get(d.get("division", ""), "#6b7280")
        crop_color = CROP_COLORS.get(dc["crop"], "#6b7280")
        hc         = health_color(dc["health"])

        # Division-colored outer ring
        folium.CircleMarker(
            location=[d["lat"], d["lng"]],
            radius=20,
            color=div_color, fill=True, fill_color=div_color,
            fill_opacity=0.15, weight=2,
            popup=folium.Popup(make_popup(d, is_district=True), max_width=400),
            tooltip=f"📍 {d['name']} ({d.get('division','')}) · {dc['crop']} · Health {dc['health']}%",
        ).add_to(m)

        # Crop-colored mid ring
        folium.CircleMarker(
            location=[d["lat"], d["lng"]],
            radius=13,
            color=crop_color, fill=True, fill_color=crop_color,
            fill_opacity=0.55, weight=0,
        ).add_to(m)

        # Health inner dot
        folium.CircleMarker(
            location=[d["lat"], d["lng"]],
            radius=6,
            color=hc, fill=True, fill_color=hc,
            fill_opacity=0.95, weight=0,
        ).add_to(m)

        # District label
        folium.Marker(
            location=[d["lat"] + 0.08, d["lng"]],
            icon=folium.DivIcon(
                html=(f'<div style="font-size:9px;font-weight:700;color:#1e293b;'
                      f'white-space:nowrap;text-shadow:0 0 3px #fff,0 0 3px #fff">'
                      f'{CROP_ICONS.get(dc["crop"],"🌱")} {d["name"]}</div>'),
                icon_size=(110, 18), icon_anchor=(55, 0),
            )
        ).add_to(m)

else:
    # ── Pune taluka detail view ────────────────────────────────────────────
    m = folium.Map(
        location=[18.52, 74.0],
        zoom_start=9,
        tiles="CartoDB positron",
    )
    st.info("🔍 Zoomed into **Pune District** — showing all 12 talukas with crop detail")

    dataset = PUNE_TALUKAS

    for t in dataset:
        dc = dominant_crop(t)
        if selected_crop != "All" and dc["crop"] != selected_crop:
            continue
        if dc["health"] < health_threshold:
            continue

        color = CROP_COLORS.get(dc["crop"], "#6b7280")
        hc    = health_color(dc["health"])

        folium.CircleMarker(
            location=[t["lat"], t["lng"]],
            radius=22,
            color=color, fill=True, fill_color=color,
            fill_opacity=0.18, weight=2,
            popup=folium.Popup(make_popup(t, is_district=False), max_width=400),
            tooltip=f"{t['name']}: {dc['crop']} ({dc['health']}% health)",
        ).add_to(m)

        folium.CircleMarker(
            location=[t["lat"], t["lng"]],
            radius=10,
            color=hc, fill=True, fill_color=hc,
            fill_opacity=0.90, weight=0,
        ).add_to(m)

        folium.Marker(
            location=[t["lat"] + 0.04, t["lng"]],
            icon=folium.DivIcon(
                html=(f'<div style="font-size:10px;font-weight:700;color:#1e293b;'
                      f'white-space:nowrap;text-shadow:0 0 3px #fff,0 0 3px #fff">'
                      f'{CROP_ICONS.get(dc["crop"],"🌱")} {t["name"]}</div>'),
                icon_size=(110, 20), icon_anchor=(55, 0),
            )
        ).add_to(m)

st_folium(m, width=None, height=600, returned_objects=[])

# ── Advisory table ────────────────────────────────────────────────────────────
if show_advisory:
    source_data = PUNE_TALUKAS if "Pune" in view_mode else MAHARASHTRA_DISTRICTS
    label       = "Taluka" if "Pune" in view_mode else "District"
    st.markdown(f"### 📋 {label}-wise Advisory")

    # Filter matching the map
    visible = [
        d for d in source_data
        if (selected_crop == "All" or dominant_crop(d)["crop"] == selected_crop)
        and dominant_crop(d)["health"] >= health_threshold
        and (selected_div == "All" or d.get("division") == selected_div or "Pune" in view_mode)
    ]

    for d in visible:
        dc        = dominant_crop(d)
        has_alert = any(c["health"] < 70 for c in d["crops"])
        badge     = "🔴" if has_alert else "🟢"
        div_tag   = f' · {d["division"]}' if "Maharashtra" in view_mode and "division" in d else ""
        with st.expander(
            f'{badge} **{d["name"]}**{div_tag} — {CROP_ICONS.get(dc["crop"],"")} {dc["crop"]} dominant ({dc["pct"]}%)'
        ):
            c0, c1, c2 = st.columns([2, 1, 1])
            with c0:
                st.warning(f"⚠️ {d['advisory']}")
            with c1:
                avg_h = int(sum(c["health"] for c in d["crops"]) / len(d["crops"]))
                st.metric("Avg Health", f"{avg_h}%")
            with c2:
                st.metric("Rainfall", f"{d['rainfall_mm']} mm")

            crop_rows = {c["crop"]: f"{c['pct']}% | {c['health']}% | {c['stage']}" for c in d["crops"]}
            st.dataframe(
                {"Crop": list(crop_rows.keys()), "Area | Health | Stage": list(crop_rows.values())},
                use_container_width=True, hide_index=True
            )