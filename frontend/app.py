import os
import requests
import streamlit as st

API_URL = os.environ.get("API_URL", "http://localhost:8000")

st.title("🎧 AI DJ")

try:
    r = requests.get(f"{API_URL}/health", timeout=3)
    st.success(f"API connectée : {r.json()}")
except Exception as e:
    st.error(f"API injoignable : {e}")