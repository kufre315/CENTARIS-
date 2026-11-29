import streamlit as st

st.set_page_config(page_title="PREDICTA", page_icon="⚽")
st.title("⚽ PREDICTA")
st.write("AI Football Predictor - Built by Kufre 🇳🇬 | v3 Pro")

# Team strengths + attack / defence
teams_data = {
    "Man City": (92, 90, 88), "Arsenal": (90, 88, 89), "Liverpool": (89, 87, 86),
    "Real Madrid": (91, 90, 87), "Barcelona": (88, 88, 84), "Bayern Munich": (88, 89, 83),
    "Inter": (86, 84, 86), "PSG": (87, 88, 82), "Chelsea": (84, 83, 82),
    "Man United": (82, 81, 80), "Tottenham": (81, 82, 78), "AC Milan": (83, 82, 81),
    "Juventus": (82, 80, 84), "Dortmund": (83, 84, 79), "Atletico Madrid": (85, 80, 87),
    "Newcastle": (83, 82, 80), "Legia Warsaw": (72, 71, 70), "Enyimba": (68, 67, 66),
    "Rangers": (76, 74, 73), "Celtic": (75, 74, 72)
}

teams = list(teams_data.keys())
home = st.selectbox("Home Team", teams)
away = st.selectbox("Away Team", teams, index=1)

if st.button("Predict Match", type="primary"):
    if home == away:
        st.error("Pick two different teams!")
    else:
        h_str, h_att, h_def = teams_data[home]
        a_str, a_att, a_def = teams_data[away]
        
        # Expected Goals
        home_xg = 1.35 + (h_att - a_def) / 25 + 0.25
        away_xg = 1.15 + (a_att - h_def) / 25
        home_xg = max(0.3, home_xg)
        away_xg = max(0.2, away_xg)
        
        # 1X2
        diff = (h_str + 4) - a_str
        home_win = 38 + diff * 1.2
        away_win = 32 - diff * 1.0
        home_win = max(15, min(70, home_win))
        away_win = max(10, min(65, away_win))
        draw = 100 - home_win - away_win
        
        total_goals = home_xg + away_xg
        
        # Over/Under 2.5
        if total_goals > 2.7:
            over = 62
        elif total_goals > 2.3:
            over = 52
        else:
            over = 38
        under = 100 - over
        
        # BTTS
        btts_yes = int(35 + (home_xg + away_xg) * 12)
        btts_yes = max(25, min(75, btts_yes))
        btts_no = 100 - btts_yes
        
        # Most likely score
        hx = round(home_xg)
        ax = round(away_xg)
        
        st.subheader(f"{home} {hx} - {ax} {away}")
        st.caption(f"Expected Goals: {home} {home_xg:.2f} | {away} {away_xg:.2f}")
        
        st.write("### 🏆 Match Result (1X2)")
        c1, c2, c3 = st.columns(3)
        c1.metric("Home Win", f"{home_win:.0f}%")
        c2.metric("Draw", f"{draw:.0f}%")
        c3.metric("Away Win", f"{away_win:.0f}%")
        
        if home_win > away_win and home_win > draw:
            st.success(f"✅ MAIN PICK: {home} to WIN")
        elif away_win > home_win and away_win > draw:
            st.success(f"✅ MAIN PICK: {away} to WIN")
        else:
            st.success(f"✅ MAIN PICK: DRAW")
        
        st.write("### ⚽ Goals Market")
        c4, c5 = st.columns(2)
        c4.metric("Over 2.5 Goals", f"{over}%")
        c5.metric("Under 2.5 Goals", f"{under}%")
        if over > under:
            st.info(f"Goals Pick: Over 2.5 Goals - Expect {total_goals:.1f} total goals")
        else:
            st.info(f"Goals Pick: Under 2.5 Goals - Expect {total_goals:.1f} total goals")
        
        st.write("### 🔥 Both Teams To Score")
        c6, c7 = st.columns(2)
        c6.metric("BTTS Yes", f"{btts_yes}%")
        c7.metric("BTTS No", f"{btts_no}%")
        
        st.write("### 🎯 Correct Score")
        st.write(f"**Most Likely Score: {hx} - {ax}**")
        st.progress(int(max(home_win, away_win, draw)))

st.write("---")
st.caption("PREDICTA v3 Pro | 1X2 + O/U + BTTS + Correct Score | Made in Nigeria 🇳🇬")
