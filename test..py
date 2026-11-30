import streamlit as st
import requests
st.title("KEY TEST")
key = st.secrets.get("API_FOOTBALL_KEY", "") or st.secrets.get("API_KEY", "")
st.write("Key found?", bool(key))
st.write("Key length:", len(key) if key else 0)
if st.button("Test"):
    r = requests.get("https://v3.football.api-sports.io/status", headers={"x-apisports-key": key.strip()}, timeout=15)
    st.write("Status:", r.status_code)
    st.write(r.text[:400])
