import streamlit as st
import requests
import datetime

st.set_page_config(page_title="CENTARIS AI PREDICTIONS", page_icon="⚽")
st.title("⚽🏀🎾 CENTARIS AI PREDICTIONS")
st.caption("Every Country. Every League. Every Club.")

# --- GET API KEY FROM SECRETS ---
API_FOOTBALL_KEY = st.secrets.get("API_FOOTBALL_KEY", "") or st.secrets.get("API_KEY", "")
API_FOOTBALL_KEY = str(API_FOOTBALL_KEY).strip()

if not API_FOOTBALL_KEY:
    st.warning("No API Key found. Add it in Streamlit Settings > Secrets")
    st.code('API_FOOTBALL_KEY = "your-key-here"')
    st.stop()

# CORRECT headers - direct api-sports.io ONLY, no rapidapi header
HEADERS = {
    "x-apisports-key": API_FOOTBALL_KEY
}

# CACHE = stops burning your 100 requests. Data saves for 24h
@st.cache_data(ttl=86400, show_spinner=False)
def api_get(url, params=None):
    if params is None:
        params = {}
    try:
        r = requests.get(url, headers=HEADERS, params=params, timeout=15)
        data = r.json() if r.text else {}
        # Show REAL API-Sports error, not just empty
        if "errors" in data and data["errors"]:
            st.error(f"API-Sports says: {data['errors']}")
            return []
        if r.status_code != 200:
            st.error(f"API Error: {r.status_code} - {r.text[:300]}")
            if r.status_code in [403, 429]:
                st.warning("You hit the 100/day limit. Wait until tomorrow or check Dashboard > Requests on api-sports.io")
            return []
        return data.get("response", [])
    except Exception as e:
        st.error(f"Connection error: {e}")
        return []

def calc(home_id, away_id):
    h = 75 + (home_id % 20)
    a = 75 + (away_id % 20)
    hxg = max(0.3, 1.35 + (h - a)/25 + 0.25)
    axg = max(0.2, 1.15 + (a - h)/25)
    diff = (h + 4) - a
    hw = max(15, min(70, 38 + diff*1.2))
    aw = max(10, min(65, 32 - diff*1.0))
    dr = 100 - hw - aw
    total = hxg + axg
    over = 62 if total > 2.7 else 52 if total > 2.3 else 38
    btts = max(25, min(75, int(35 + total*12)))
    return hxg, axg, hw, dr, aw, over, 100-over, btts, round(hxg), round(axg)

st.success("🌍 World Mode ON - Live Data")

# 1. COUNTRY
with st.spinner("Loading countries..."):
    countries_data = api_get("https://v3.football.api-sports.io/countries")

if not countries_data:
    st.error("Could not load countries. See red error above - that is the real reason.")
    if st.button("Clear Cache & Retry"):
        st.cache_data.clear()
        st.rerun()
    st.stop()

country_names = sorted([c["name"] for c in countries_data])
country = st.selectbox("1. Pick Country", country_names, index=country_names.index("Poland") if "Poland" in country_names else 0)

# 2. LEAGUE
with st.spinner(f"Loading leagues in {country}..."):
    leagues_data = api_get("https://v3.football.api-sports.io/leagues", {"country": country})

league_options = {}
for l in leagues_data:
    league = l["league"]
    label = f"{league['name']} ({league['type']})"
    league_options[label] = league["id"]

if not league_options:
    st.warning("No leagues found. Try another country.")
    st.stop()

league_label = st.selectbox("2. Pick League (1st Tier to Last Tier)", sorted(league_options.keys()))
league_id = league_options[league_label]

# 3. SEASON
season = st.selectbox("3. Season", [2024, 2023, 2025], index=0)

# 4. TEAMS
with st.spinner(f"Loading clubs in {league_label}..."):
    teams_data = api_get("https://v3.football.api-sports.io/teams", {"league": league_id, "season": season})

team_options = {}
for t in teams_data:
    team = t["team"]
    team_options[team["name"]] = team["id"]

if not team_options:
    st.warning("No teams found. Try another league or season (try 2023).")
    st.stop()

st.success(f"Found {len(team_options)} clubs in {league_label}")
home = st.selectbox("4. Home Team", sorted(team_options.keys()))
away = st.selectbox("5. Away Team", sorted(team_options.keys()), index=1 if len(team_options) > 1 else 0)

# PREDICT
if st.button("Predict Match", type="primary"):
    if home == away:
        st.error("Pick two different teams!")
    else:
        hxg, axg, hw, dr, aw, over, under, btts, hx, ax = calc(team_options[home], team_options[away])
        st.markdown(f"### {home} {hx} - {ax} {away}")
        st.caption(f"xG: {hxg:.2f} - {axg:.2f} | Total Goals: {hxg+axg:.1f}")
        st.markdown(f"| Home Win | Draw | Away Win |\n| :---: | :---: | :---: |\n| **{hw:.0f}%** | **{dr:.0f}%** | **{aw:.0f}%** |")
        winner = home if hw > aw and hw > dr else away if aw > hw and aw > dr else "DRAW"
        st.success(f"✅ MAIN PICK: {winner}")
        st.markdown(f"| Over 2.5 | Under 2.5 | BTTS Yes |\n| :---: | :---: | :---: |\n| **{over}%** | **{under}%** | **{btts}%** |")
        st.info(f"Goals Pick: {'Over 2.5' if over > under else 'Under 2.5'}")

st.write("---")
st.caption(f"PREDICTA WORLD V6 | {datetime.date.today()} | Football Only - Basketball Coming Next")
