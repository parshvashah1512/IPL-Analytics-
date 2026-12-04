from pathlib import Path

import pandas as pd
import streamlit as st

st.set_page_config(page_title="IPL Cricket Stats", layout="wide")
st.title("IPL Cricket Stats")

st.sidebar.header("Filters")
category = st.sidebar.radio("Show stats for", ["Batting", "Bowling"])

if category == "Batting":
    data = pd.read_csv(Path(__file__).with_name("ipl_player_season_stats.csv"))
    player_col = "batter"
    sort_col = "Runs"
else:
    data = pd.read_csv(Path(__file__).with_name("ipl_bowler_season_stats.csv"))
    player_col = "bowler"
    sort_col = "Wickets"

data["season"] = data["season"].astype(str)
import re

def season_sort_key(value):
    match = re.search(r"\d{4}", str(value))
    return int(match.group()) if match else 0

seasons = sorted(
    data["season"].dropna().astype(str).unique(),
    key=season_sort_key,
    reverse=True
)

selected_seasons = st.sidebar.multiselect(
    "Seasons", options=seasons, default=seasons
)
view = st.sidebar.radio("View", ["Leaderboard", "Single player"])

if not selected_seasons:
    st.info("Select at least one season.")
    st.stop()

filtered = data[data["season"].isin(selected_seasons)]

def summarize(group):
    if category == "Batting":
        innings = int(group["Inns"].sum())
        runs = int(group["Runs"].sum())
        balls = int(group["Balls"].sum())
        outs = int(group["Outs"].sum())
        return {
            "Innings": innings,
            "Runs": runs,
            "Balls": balls,
            "Outs": outs,
            "Average": round(runs / outs, 2) if outs else None,
            "Strike Rate": round(100 * runs / balls, 2) if balls else None,
        }

    innings = int(group["Innings"].sum())
    runs = int(group["Runs_Conceded"].sum())
    balls = int(group["Legal_Balls"].sum())
    wickets = int(group["Wickets"].sum())
    return {
        "Innings": innings,
        "Runs Conceded": runs,
        "Legal Balls": balls,
        "Wickets": wickets,
        "Average": round(runs / wickets, 2) if wickets else None,
        "Economy": round(6 * runs / balls, 2) if balls else None,
        "Bowling Strike Rate": round(balls / wickets, 2) if wickets else None,
    }

if view == "Leaderboard":
    rows = [
        {"Player": player, **summarize(group)}
        for player, group in filtered.groupby(player_col)
    ]
    table = pd.DataFrame(rows).sort_values(sort_col, ascending=False)
    st.subheader(f"{category} leaderboard")
else:
    player = st.sidebar.selectbox(
        "Player", sorted(filtered[player_col].unique())
    )
    player_data = filtered[filtered[player_col] == player]

    rows = [
        {"Season": season, **summarize(group)}
        for season, group in player_data.groupby("season")
    ]
    rows.append({"Season": "Overall", **summarize(player_data)})
    table = pd.DataFrame(rows)
    st.subheader(player)

st.dataframe(table, use_container_width=True, hide_index=True)
st.download_button(
    "Download table as CSV",
    data=table.to_csv(index=False).encode("utf-8"),
    file_name=f"ipl_{category.lower()}_stats.csv",
    mime="text/csv",
)
