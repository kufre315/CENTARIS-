import streamlit as st
import datetime

st.set_page_config(page_title="PREDICTA", page_icon="⚽", layout="centered")

# --- PRO DESIGN FIX FOR IPHONE ---
st.markdown("""
<style>
    .main { padding: 0.5rem; }
    .stButton > button { width: 100%; background: #E63946; color: white; border-radius: 12px; height: 50px; font-size: 18px; font-weight: bold; border: none; }
    .tip-card { background: #f0f2f6; border-radius: 12px; padding: 12px; margin-bottom: 10px; border-left: 5px solid #00C853; }
    .pred-box { background: #E8F5E9; border-radius: 12px; padding: 12px; text-align: center; font-weight: bold; color: #1B5E20; }
    .score-box { background: #111; color: white; border-radius: 12px; padding: 15px; text-align: center; }
    h1 { font-size: 32px !important; }
    h2 { font-size: 22px !important; }
    h3 { font-size: 18px !important; }
</style>
""", unsafe_allow_html=True)

st.title("⚽ PREDICTA")
st.caption("AI Football Predictor - Built by Kufre 🇳🇬 | V4 Pro")

# --- TEAMS ---
teams_data = {
    "Man City": (92, 90, 88), "Arsenal": (90, 88, 89), "Liverpool": (89, 87, 86),
    "Real Madrid": (91, 90, 87), "Barcelona": (88, 88, 84), "Bayern Munich": (88, 89, 83),
    "Inter": (86, 84, 86), "PSG": (87, 88, 82), "Chelsea": (84, 83, 82),
    "Man United": (82, 81, 80), "Tottenham": (81, 82, 78), "AC Milan": (83, 82, 81),
    "Juventus": (82, 80, 84), "Dortmund": (83, 84, 79), "Atletico Madrid": (85, 80, 87),
    "Newcastle": (83, 82, 80),
    "Legia Warsaw": (74, 73, 71), "Jagiellonia": (71, 70, 69), "Lech Poznan": (72, 71, 70), "Wisla Krakow": (68, 67, 66),
    "Enyimba": (68, 67, 66), "Rangers": (70, 69, 68), "Remo Stars": (67, 66, 65),
    "Rangers FC": (76, 74, 73), "Celtic": (75, 74, 72)
}

def calc(home, away):
    h_str, h_att, h_def = teams_data[home]
    a_str, a_att, a_def = teams_data[away]
    home_xg = max(0.3, 1.35 + (h_att - a_def)/25 + 0.25)
    away_xg = max(0.2, 1.15 + (a_att - h_def)/25)
    diff = (h_str + 4) - a_str
    hw = max(15, min(70, 38 + diff*1.2))
    aw = max(10, min(65, 32 - diff*1.0))
    dr = 100 - hw - aw
    total = home_xg + away_xg
    over = 62 if total > 2.7 else 52 if total > 2.3 else 38
    btts = max(25, min(75, int(35 + total*12)))
    return home_xg, away_xg, hw, dr, aw, over, 100-over, btts, round(home_xg), round(away_xg)

# --- DAILY TIPS - V4 ---
st.subheader(f"🔥 Today's Tips - {datetime.date.today().strftime('%d %b')}")
st.caption("Top 3 safest picks today")

daily = [
    ("Man City", "Newcastle"),
    ("Real Madrid", "Atletico Madrid"),
    ("Bayern Munich", "Dortmund"),
]

for h, a in daily:
    hxg, axg, hw, dr, aw, over, under, btts, hx, ax = calc(h, a)
    pick = h if hw > aw else a if aw > hw else "Draw"
    st.markdown(f"""
    <div class="tip-card">
    <b>{h} vs {a}</b> &nbsp; → &nbsp; <b>{hx} - {ax}</b><br>
    ✅ Pick: <b>{pick} Win</b> ({max(hw,aw):.0f}%) &nbsp; | &nbsp; Over 2.5: {over}% &nbsp; | &nbsp; BTTS: {btts}%
    </div>
    """, unsafe_allow_html=True)

st.write("---")

# --- PREDICTOR ---
st.subheader("🎯 Predict Any Match")
teams = list(teams_data.keys())
home = st.selectbox("Home Team", teams)
away = st.selectbox("Away Team", teams, index=1)

if st.button("Predict Match"):
    if home == away:
        st.error("Pick two different teams!")
    else:
        hxg, axg, hw, dr, aw, over, under, btts, hx, ax = calc(home, away)
        
        st.markdown(f"""
        <div class="score-box">
        <div style="font-size:14px; color:#aaa;">PREDICTED SCORE</div>
        <div style="font-size:28px; font-weight:bold;">{home} {hx} - {ax} {away}</div>
        <div style="font-size:13px; color:#ccc;">xG: {hxg:.2f} - {axg:.2f} &nbsp; | &nbsp; Total Goals: {hxg+axg:.1f}</div>
        </div>
        """, unsafe_allow_html=True)
        
        st.write("")
        # Fixed design: use 3 columns that stay side-by-side on mobile via markdown table
        st.markdown(f"""
        | Home Win | Draw | Away Win |
        | :---: | :---: | :---: |
        | **{hw:.0f}%** | **{dr:.0f}%** | **{aw:.0f}%** |
        """)
        
        winner = home if hw > aw and hw > dr else away if aw > hw and aw > dr else "DRAW"
        st.markdown(f'<div class="pred-box">✅ MAIN PICK: {winner} {"to WIN" if winner != "DRAW" else ""}</div>', unsafe_allow_html=True)
        
        st.write("### ⚽ Goals")
        st.markdown(f"""
        | Over 2.5 | Under 2.5 | BTTS Yes |
        | :---: | :---: | :---: |
        | **{over}%** | **{under}%** | **{btts}%** |
        """)
        st.info(f"Goals Pick: {'Over 2.5' if over > under else 'Under 2.5'} - Expect {hxg+axg:.1f} goals")

st.write("---")
st.caption("PREDICTA V4 | Daily Tips + 1X2 + O/U + BTTS + Correct Score | Made in Nigeria 🇳🇬 for Poland 🇵🇱")
st.caption("⚠️ For fun & analysis only. Not betting advice.")
