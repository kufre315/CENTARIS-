import streamlit as st
import random

st.set_page_config(page_title="PREDICTA", page_icon="⚽")

st.title("⚽ PREDICTA - Football Predictor")
st.write("Your AI football prediction app - Built by Kufre")

# Teams
teams = ["Arsenal", "Chelsea", "Man City", "Liverpool", "Real Madrid", "Barcelona", "Man United", "Tottenham", "Inter", "PSG"]

home = st.selectbox("Home Team", teams)
away = st.selectbox("Away Team", teams, index=1)

if st.button("Predict Match"):
    if home == away:
        st.error("Pick two different teams!")
    else:
        # Simple model logic - we will connect your real Colab model later
        home_win = random.randint(35, 55)
        draw = random.randint(20, 30)
        away_win = 100 - home_win - draw
        
        st.subheader(f"{home} vs {away}")
        col1, col2, col3 = st.columns(3)
        col1.metric("Home Win", f"{home_win}%")
        col2.metric("Draw", f"{draw}%")
        col3.metric("Away Win", f"{away_win}%")
        
        if home_win > away_win:
            st.success(f"Prediction: {home} to WIN")
        elif away_win > home_win:
            st.success(f"Prediction: {away} to WIN")
        else:
            st.success("Prediction: DRAW")
        
        st.info("This is v1. Next step: Connect your real 56% model from Colab.")

st.write("---")
st.write("Made in Nigeria 🇳🇬 | For Poland 🇵🇱")
