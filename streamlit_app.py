
import re
from pathlib import Path

import pandas as pd
import streamlit as st

st.set_page_config(page_title="IPL Analytics", layout="wide")
st.title("IPL Analytics")

st.sidebar.header("Filters")
mode = st.sidebar.radio("Stats", ["Batting", "Bowling"])
view = st.sidebar.radio("View", ["Overall", "Phase-wise"])
display_mode = st.sidebar.radio("Display", ["Leaderboard", "Single player"])

if mode == "Batting":
    overall_file = "ipl_player_season_stats.csv"
    phase_file = "ipl_batting_phase.csv"
    sort_column = "Runs Scored"
else:
    overall_file = "ipl_bowler_season_stats.csv"
    phase_file = "ipl_bowling_phase.csv"
    sort_column = "Wickets"

filename = overall_file if view == "Overall" else phase_file
data = pd.read_csv(Path(__file__).with_name(filename))
data["Season"] = data["Season"].astype(str)

def season_sort_key(value):
    match = re.search(r"\d{4}", str(value))
    return int(match.group()) if match else 0

seasons = sorted(data["Season"].dropna().unique(), key=season_sort_key)
selected_seasons = st.sidebar.multiselect(
    "Seasons", seasons, default=seasons
)

if not selected_seasons:
    st.info("Select at least one season.")
    st.stop()

data = data[data["Season"].isin(selected_seasons)].copy()
st.caption("Seasons: " + ", ".join(selected_seasons))

selected_player = None
if display_mode == "Single player":
    players = sorted(data["Player"].dropna().unique())
    if not players:
        st.info("No players match the selected filters.")
        st.stop()
    selected_player = st.sidebar.selectbox("Player", players)
    data = data[data["Player"] == selected_player]

selected_phases = []
combine_phases = False

if view == "Phase-wise":
    phase_order = ["Powerplay", "Middle", "Death"]
    selected_phases = st.sidebar.multiselect(
        "Phases", phase_order, default=phase_order
    )
    if not selected_phases:
        st.info("Select at least one phase.")
        st.stop()

    combine_phases = st.sidebar.checkbox(
        "Combine selected phases", value=False
    )
    data = data[data["Phase"].isin(selected_phases)].copy()

if mode == "Batting":
    if view == "Overall":
        sum_columns = [
            "Innings", "Runs Scored", "Balls Faced", "Dismissals",
            "Not Outs", "4s", "6s",
        ]
    else:
        sum_columns = [
            "Innings", "Runs Scored", "Balls Faced",
            "Dismissals", "4s", "6s",
        ]
else:
    sum_columns = [
        "Bowling Innings", "Runs Conceded", "Legal Balls", "Wickets",
    ]

if view == "Overall":
    group_columns = [] if display_mode == "Single player" else ["Player"]
elif combine_phases:
    group_columns = [] if display_mode == "Single player" else ["Player"]
else:
    group_columns = ["Phase"]
    if display_mode == "Leaderboard":
        group_columns = ["Player", "Phase"]

# Do not add phase-innings together when combining phases:
# one batting or bowling innings can cover more than one phase.
if view == "Phase-wise" and combine_phases:
    sum_columns = [
        column for column in sum_columns
        if column not in ("Innings", "Bowling Innings")
    ]

if group_columns:
    table = data.groupby(group_columns, as_index=False)[sum_columns].sum()
else:
    table = pd.DataFrame([
        {column: data[column].sum() for column in sum_columns}
    ])

if view == "Phase-wise" and combine_phases:
    table.insert(0, "Phases", " + ".join(selected_phases))

if mode == "Batting":
    table["Batting Average"] = (
        table["Runs Scored"] / table["Dismissals"].replace(0, pd.NA)
    )
    table["Strike Rate"] = (
        100 * table["Runs Scored"] / table["Balls Faced"].replace(0, pd.NA)
    )

    if view == "Overall":
        columns = [
            "Innings", "Runs Scored", "Balls Faced", "Dismissals",
            "Not Outs", "4s", "6s", "Batting Average", "Strike Rate",
        ]
    else:
        table = table.drop(columns=["Batting Average"], errors="ignore")
        if not combine_phases:
            table = table.rename(columns={"Innings": "Phase Innings"})
            columns = [
                "Phase Innings", "Runs Scored", "Balls Faced",
                "Dismissals", "4s", "6s", "Strike Rate",
            ]
        else:
            columns = [
                "Runs Scored", "Balls Faced", "Dismissals",
                "4s", "6s", "Strike Rate",
            ]
else:
    table["Bowling Average"] = (
        table["Runs Conceded"] / table["Wickets"].replace(0, pd.NA)
    )
    table["Economy Rate"] = (
        6 * table["Runs Conceded"] / table["Legal Balls"].replace(0, pd.NA)
    )
    table["Bowling Strike Rate"] = (
        table["Legal Balls"] / table["Wickets"].replace(0, pd.NA)
    )
    table["Overs Bowled"] = table["Legal Balls"].apply(
        lambda balls: f"{int(balls) // 6}.{int(balls) % 6}"
    )

    if view == "Phase-wise" and not combine_phases:
        table = table.rename({
            "Bowling Innings": "Phase Bowling Innings"
        }, axis=1)
        innings_column = "Phase Bowling Innings"
    elif view == "Overall":
        innings_column = "Bowling Innings"
    else:
        innings_column = None

    columns = []
    if innings_column:
        columns.append(innings_column)
    columns += [
        "Overs Bowled", "Legal Balls", "Runs Conceded", "Wickets",
        "Bowling Average", "Economy Rate", "Bowling Strike Rate",
    ]

if view == "Phase-wise" and not combine_phases:
    phase_order_map = {"Powerplay": 0, "Middle": 1, "Death": 2}
    table["_Phase Order"] = table["Phase"].map(phase_order_map)
    table = table.sort_values(
        ["_Phase Order", sort_column], ascending=[True, False]
    ).drop(columns="_Phase Order")
else:
    table = table.sort_values(sort_column, ascending=False)

if display_mode == "Leaderboard":
    columns = ["Player"] + columns
if view == "Phase-wise" and not combine_phases:
    columns = ["Phase"] + columns
if view == "Phase-wise" and combine_phases:
    columns = ["Phases"] + columns

table = table[columns].round(2)

if display_mode == "Single player":
    st.subheader(selected_player)
else:
    st.subheader(f"{mode} leaderboard")

rate_columns = (
    ["Batting Average", "Strike Rate"]
    if mode == "Batting"
    else ["Bowling Average", "Economy Rate", "Bowling Strike Rate"]
)
formatters = {
    column: "{:.2f}"
    for column in rate_columns
    if column in table.columns
}

st.dataframe(
    table.style.format(formatters, na_rep="—"),
    use_container_width=True,
    hide_index=True,
)
st.download_button(
    "Download table as CSV",
    data=table.to_csv(index=False, float_format="%.2f").encode("utf-8"),
    file_name=f"ipl_{mode.lower()}_stats.csv",
    mime="text/csv",
)
