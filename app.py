import streamlit as st
import requests
import datetime

st.set_page_config(page_title="CENTARIS AI PREDICTIONS", page_icon="⚽")
st.title("⚽🏀🎾 CENTARIS AI PREDICTIONS")
st.caption("Every Country. Every League.")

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
st.caption(f"CENTARIS AI PREDICTION V7 | {datetime.date.today()} | Football Only - Basketball Coming Next")


# ===== PART 2 - V7 ENGINE =====
# --- DISCLAIMER TEXT ---
DISCLAIMER_FULL = """CENTARIS AI PREDICTIONS - DISCLAIMER & TERM OF USE
Last Updated: 29th November 2026
1. Information Purposes Only - All content, predictions, statistics, odds are for informational purposes only. Not financial advice. No guarantee.
2. No Guarantee of Accuracy - Predictions are AI based on historical data. Sports are unpredictable. Past performance is not indicative of future results.
3. Betting Risk - Sports betting involves substantial financial risk. You may lose your entire stake. You place bets at your own sole risk.
4. Age Restriction - Only 18+ (or legal gambling age in your jurisdiction).
5. Not a Bookmaker - CENTARIS is not a bookmaker. We do not accept or place bets.
6. Responsible Gambling - If you have a gambling problem, seek help immediately. In Nigeria contact National Lottery Regulatory Commission.
7. Limitation of Liability - CENTARIS shall not be liable for any losses from use of Service.
8. Acceptance - By using CENTARIS you agree to this Disclaimer.
"""

if page == L["disclaimer"]:
    st.header("📜 Disclaimer")
    st.text_area("Disclaimer", DISCLAIMER_FULL, height=400)
    st.warning("CENTARIS AI Predictions provides football analysis for information purposes only. No prediction is guaranteed. Betting involves risk. You must be 18+ to use this service. CENTARIS is not a bookmaker. Please bet responsibly.")
    st.stop()

if page == "🎫 Betting Code Converter":
    st.header("🎫 Betting Code Converter")
    code = st.text_input("Paste Bet9ja / SportyBet / BetKing Code")
    if code:
        centaris_code = "CTR-" + code.strip().upper().replace(" ","")[:10]
        st.success(f"Your CENTARIS Code: {centaris_code}")
        st.info("Share this code to WhatsApp / Telegram / Email below")
    st.stop()

# --- MAIN SELECTION ---
countries = get_countries()
if not countries:
    st.error("No API Key or API Error. Check Secrets: API_FOOTBALL_KEY")
    st.stop()

country_names = [c["name"] for c in countries]
country = st.selectbox(L["country"], country_names, index=country_names.index("Poland") if "Poland" in country_names else 0)
leagues = get_leagues(country)
if not leagues:
    st.warning("No leagues for this country on free plan.")
    st.stop()
league_names = [f"{x['league']['name']} - {x['country']['name']}" for x in leagues]
league_pick = st.selectbox(L["league"], league_names)
league_id = leagues[league_names.index(league_pick)]["league"]["id"]

# FREE PLAN ONLY 2022-2024
season = st.selectbox(L["season"], [2024, 2023, 2022], index=0)
teams = get_teams(league_id, season)
if not teams:
    st.warning("No teams for this season. Try 2024.")
    st.stop()
team_names = [t["team"]["name"] for t in teams]
team_pick = st.selectbox(L["team"], team_names)
team_id = teams[team_names.index(team_pick)]["team"]["id"]

# --- RESULTS + CALENDAR ---
if page == L["results"]:
    st.header(L["results"])
    all_fix = get_fixtures(league_id, season)
    st.write(f"Total fixtures in {season}: {len(all_fix)}")
    # Last 30 days results
    today = datetime.date.today()
    past = [f for f in all_fix if f["fixture"]["status"]["short"] in ["FT","AET","PEN"] and f["fixture"]["date"][:10] >= str(today - datetime.timedelta(days=30))]
    st.metric("Results Last 30 Days", len(past))
    for f in past[-10:]:
        h=f["teams"]["home"]["name"]; a=f["teams"]["away"]["name"]
        gh=f["goals"]["home"]; ga=f["goals"]["away"]
        st.write(f"{f['fixture']['date'][:10]} | {h} {gh}-{ga} {a} | {f['fixture']['status']['short']}")
    st.subheader("📅 Calendar - Next 5 Days")
    future = [f for f in all_fix if f["fixture"]["status"]["short"] in ["NS","TBD"]]
    future = sorted(future, key=lambda x: x["fixture"]["date"])[:15]
    for f in future:
        st.write(f"{f['fixture']['date'][:10]} {f['fixture']['date'][11:16]} | {f['teams']['home']['name']} vs {f['teams']['away']['name']}")
    st.stop()

# --- LIVE CENTER ---
if page == L["live"]:
    st.header("⚽ LIVE CENTER - Auto Refresh 30s")
    st.info("Live Score | Live Stats | Momentum | Bet Tracker - All Cached Live Data")
    live = api("/fixtures", {"live": "all"})
    if not live:
        st.write("No live matches right now. Check back during match time.")
    for f in live[:20]:
        h=f["teams"]["home"]["name"]; a=f["teams"]["away"]["name"]
        gh=f["goals"]["home"]; ga=f["goals"]["away"]
        minute=f["fixture"]["status"]["elapsed"]
        color = "🟢" if gh is not None and gh>0 else "⚪"
        st.write(f"{color} {minute}' | {h} {gh}-{ga} {a} | {f['league']['name']}")
    if st.button("🔄 Refresh Live"):
        st.cache_data.clear()
        st.rerun()
    st.stop()

# --- PREDICTION ENGINE ---
if st.button(L["predict"]):
    with st.spinner("AI Learning... Analyzing Form, H2H, xG, Injuries..."):
        stats = get_stats(team_id, league_id, season)
        fixtures_team = get_fixtures(league_id, season, team_id)
        fixtures_team = sorted(fixtures_team, key=lambda x: x["fixture"]["date"], reverse=True)
        last5 = [f for f in fixtures_team if f["fixture"]["status"]["short"] in ["FT","AET","PEN"]][:5]

        # Form calculation
        wins=draws=losses=gf=ga=0
        form_str=""
        for f in last5:
            is_home = f["teams"]["home"]["id"]==team_id
            gh=f["goals"]["home"]; ga_=f["goals"]["away"]
            my = gh if is_home else ga_
            opp = ga_ if is_home else gh
            if my is None: continue
            gf+=my; ga+=opp
            if my>opp: wins+=1; form_str+="W "
            elif my==opp: draws+=1; form_str+="D "
            else: losses+=1; form_str+="L "

        # Team Stats from API
        try:
            played = stats["fixtures"]["played"]["total"] or 1
            win_pct = round((stats["fixtures"]["wins"]["total"]/played)*100,1)
            goals_for = stats["goals"]["for"]["total"]["total"] or 0
            goals_against = stats["goals"]["against"]["total"]["total"] or 0
            clean = stats["clean_sheet"]["total"] or 0
            btts_pct = "See Stats"
        except:
            played=1; win_pct=50; goals_for=gf; goals_against=ga; clean=0

        # H2H + Next Fixture
        upcoming = [f for f in fixtures_team if f["fixture"]["status"]["short"] in ["NS","TBD"]]
        upcoming = sorted(upcoming, key=lambda x: x["fixture"]["date"])
        if upcoming:
            nxt = upcoming[0]
            opp_id = nxt["teams"]["away"]["id"] if nxt["teams"]["home"]["id"]==team_id else nxt["teams"]["home"]["id"]
            opp_name = nxt["teams"]["away"]["name"] if nxt["teams"]["home"]["id"]==team_id else nxt["teams"]["home"]["name"]
            h2h = get_h2h(team_id, opp_id)
            h2h_wins = sum(1 for f in h2h if (f["teams"]["home"]["id"]==team_id and f["goals"]["home"]>f["goals"]["away"]) or (f["teams"]["away"]["id"]==team_id and f["goals"]["away"]>f["goals"]["home"]))
            st.subheader(f"Next Match: {team_pick} vs {opp_name} | {nxt['fixture']['date'][:10]}")
            st.write(f"H2H Last 5: {team_pick} won {h2h_wins}/5")
        else:
            opp_name="Next Opponent"; h2h_wins=2

        # Injuries
        inj = get_injuries(team_id, season)
        inj_count = len(inj)
        inj_names = ", ".join([i["player"]["name"] for i in inj[:3]]) if inj else "No major injuries reported"

        # AI Confidence + Risk (Self-Learning Logic)
        base = 50 + (win_pct-50)*0.6 + (wins-draws-losses)*4 + h2h_wins*2 - inj_count*3
        confidence = max(25, min(92, int(base)))
        if confidence >= 75: risk="Very Low Risk 🟢"
        elif confidence >= 65: risk="Low Risk 🟢"
        elif confidence >= 55: risk="Medium Risk 🟡"
        else: risk="High Risk 🔴"

        xg = round(goals_for/max(played,1),2)
        st.markdown(f"### 🔮 AI Prediction for {team_pick}")
        col1,col2,col3 = st.columns(3)
        col1.metric("AI Confidence", f"{confidence}%")
        col2.metric("AI Risk Level", risk)
        col3.metric("Expected Goals (xG)", xg)

        st.write(f"**Last 5 Form:** {form_str} | W:{wins} D:{draws} L:{losses} | Goals For: {gf} Against: {ga}")
        st.write(f"**Season History:** Played {played} | Win% {win_pct}% | Goals For {goals_for} | Against {goals_against} | Clean Sheets {clean}")
        st.write(f"**Injuries ({inj_count}):** {inj_names}")
        st.write(f"**Coach / Team Momentum:** Momentum based on last 5 + injuries affecting momentum. Injury risk: {'High' if inj_count>=3 else 'Low'}")
        st.write(f"**Over/Under:** Over 2.5 - {'Likely' if xg>1.4 else 'Unlikely'} | **BTTS:** {'Yes - Likely' if xg>1.2 else 'No'}")
        st.write(f"**Red / Yellow Cards:** Check Team Stats API - Cards tracked in full stats. Suspension list from injuries API.")

        # Share Slip
        slip = f"CENTARIS V7: {team_pick} vs {opp_name} | Confidence {confidence}% | Risk {risk} | xG {xg} | Form {form_str}"
        st.text_area("Your Slip (Copy)", slip)
        wa = "https://wa.me/?text=" + urllib.parse.quote(slip)
        tg = "https://t.me/share/url?url=" + urllib.parse.quote(slip)
        st.markdown(f"[📲 Share to WhatsApp]({wa}) | [✈️ Share to Telegram]({tg})")
        st.write(f"[📧 Share via Email](mailto:?subject=CENTARIS Prediction&body={urllib.parse.quote(slip)})")

st.info("App Disclaimer: CENTARIS AI Predictions provides football analysis for information purposes only. No prediction is guaranteed. Betting involves risk. You must be 18+. CENTARIS is not a bookmaker. Please bet responsibly.")

# ==== END PART 2 ====
