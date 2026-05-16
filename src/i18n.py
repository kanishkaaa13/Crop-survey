import json
import os
import streamlit as st

lang_options = {"English": "en", "हिंदी": "hi", "मराठी": "mr"}
selected_lang = st.sidebar.selectbox("🌐 Language / भाषा", list(lang_options.keys()), key="selected_lang")
lang_code = lang_options[selected_lang]


def load_translations(lang):
    path = os.path.join("translations", f"{lang}.json")
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    return {}


trans = load_translations(lang_code)


def T(en, mr=None, hi=None):
    if lang_code == "mr" and mr:
        return mr
    if lang_code == "hi" and hi:
        return hi
    return en
