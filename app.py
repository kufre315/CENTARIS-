import streamlit as st

st.set_page_config(page_title="PREDICTA", page_icon="⚽")

st.title("⚽ PREDICTA")
st.write("AI Football Predictor - Built by Kufre 🇳🇬")

# Real team strengths - based on form
strength = {
    "Man City": 92, "Arsenal": 90, "Real Madrid": 91, "Liverpool": 89,
    "Barcelona": 88, "Bayern Munich": 88, "Inter": 86, "PSG": 87,
    "Chelsea": 84, "Man United": 82, "Tottenham": 81, "AC Milan": 83,
    "Juventus": 82, "Dortmund": 83, "Atletico Madrid": 85, "Newcastle": 83
}

league = st.selectbox("League", ["Premier League", "La Liga", "Serie A", "All Teams"])

teams = list(strength.keys())
home = st.selectbox("Home Team", teams)
away = st.selectbox("Away Team", teams, index=1)

if st.button("Predict Match", type="primary"):
    if home == away:
        st.error("Pick two different teams!")
    else:
        # Real logic: Home advantage + strength difference
        h = strength[home] + 4  # Home advantage
        a = strength[away]
        diff = h - a
        
        home_win = 38 + diff * 1.2
        away_win = 32 - diff * 1.0
        draw = 100 - home_win - away_win
        
        # Keep in range
        home_win = max(15, min(70, home_win))
        away_win = max(10, min(65, away_win))
        draw = 100 - home_win - away_win
        
        st.subheader(f"{home} vs {away}")
        col1, col2, col3 = st.columns(3)
        col1.metric("Home Win", f"{home_win:.0f}%")
        col2.metric("Draw", f"{draw:.0f}%")
        col3.metric("Away Win", f"{away_win:.0f}%")
        
        st.progress(int(home_win))
        
        if home_win > away_win and home_win > draw:
            st.success(f"✅ Prediction: {home} to WIN")
            st.write(f"Confidence: {home_win:.0f}% - {home} is stronger at home")
        elif away_win > home_win and away_win > draw:
            st.success(f"✅ Prediction: {away} to WIN")
            st.write(f"Confidence: {away_win:.0f}% - {away} is stronger even away")
        else:
            st.success(f"✅ Prediction: DRAW")
            st.write("Teams are very evenly matched")

st.write("---")
st.caption("PREDICTA v2 | Team Strength Model | Made in Nigeria 🇳🇬 for Poland 🇵🇱")
