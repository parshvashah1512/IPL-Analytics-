import re
from pathlib import Path

import pandas as pd
import streamlit as st

st.set_page_config(page_title="IPL Analytics", layout="wide")
st.title("IPL Analytics")

st.sidebar.header("Filters")
mode = st.sidebar.radio("Performance Analysis", ["Batting", "Bowling", "Batter-Bowler Matchup"])
if mode == "Batter-Bowler Matchup":
    matchup = pd.read_csv(Path(__file__).with_name("ipl_batter_bowler_matchups.csv"))
    batters = sorted(matchup["Batter"].dropna().unique())
    selected_batters = st.sidebar.multiselect(
        "Batter(s)", batters, default=[], placeholder="Select Batter(s)"
    )
    bowlers = sorted(matchup["Bowler"].dropna().unique())
    selected_bowlers = st.sidebar.multiselect(
        "Bowler(s)", bowlers, default=[], placeholder="Select Bowler(s)"
    )

    seasons = sorted(matchup["Season"].dropna().astype(str).unique(), reverse=True)
    chosen_seasons = st.sidebar.multiselect("Season(s)", seasons, default=seasons)
    matchup = matchup[matchup["Season"].astype(str).isin(chosen_seasons)]
    if not chosen_seasons:
        st.info("Select at least one season to view matchup data.")
        st.stop()

    venues = sorted(matchup["Venue"].dropna().unique())
    selected_venues = st.sidebar.multiselect("Venues", venues)
    if selected_venues:
        matchup = matchup[matchup["Venue"].isin(selected_venues)]
    over_range = st.sidebar.slider("Over Range", min_value=1, max_value=20, value=(1, 20))
    matchup = matchup[matchup["Over"].between(over_range[0], over_range[1])]
    if matchup.empty:
        st.info("No matchup records match the selected season, venue, and over range.")
        st.stop()

    if not selected_batters or not selected_bowlers:
        st.info("Select at least one batter and one bowler to view matchup analysis.")
        st.stop()

    selected = matchup[
        matchup["Batter"].isin(selected_batters)
        & matchup["Bowler"].isin(selected_bowlers)
    ]
    if selected.empty:
        st.info("No matchup records are available for the selected players and filters.")
        st.stop()
    total = selected[["Runs", "Balls Faced", "Wickets"]].sum()
    strike_rate = 100 * total["Runs"] / total["Balls Faced"] if total["Balls Faced"] else 0
    st.subheader(f"{', '.join(selected_batters)} vs {', '.join(selected_bowlers)}")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Runs Scored", int(total["Runs"]))
    c2.metric("Balls Faced", int(total["Balls Faced"]))
    c3.metric("Wickets", int(total["Wickets"]))
    c4.metric("Strike Rate", f"{strike_rate:.2f}")

    pair_summary = selected.groupby(
        ["Batter", "Bowler"], as_index=False
    )[["Runs", "Balls Faced", "Wickets"]].sum()
    pair_summary["Strike Rate"] = (
        100 * pair_summary["Runs"] / pair_summary["Balls Faced"].replace(0, pd.NA)
    )
    pair_summary = pair_summary.rename(columns={"Runs": "Runs Scored"})
    st.subheader("Batter-Bowler Breakdown")
    st.dataframe(pair_summary.round(2), use_container_width=True, hide_index=True)

    by_season = selected.groupby(
        ["Season", "Batter", "Bowler"], as_index=False
    )[["Runs", "Balls Faced", "Wickets"]].sum()
    by_season["Strike Rate"] = (
        100 * by_season["Runs"] / by_season["Balls Faced"].replace(0, pd.NA)
    )
    by_season = by_season.rename(columns={"Runs": "Runs Scored"})
    st.subheader("Season-by-Season")
    st.dataframe(by_season.round(2), use_container_width=True, hide_index=True)
    st.download_button("Export Matchup Data", selected.to_csv(index=False).encode("utf-8"),
                       file_name="ipl_batter_bowler_matchup.csv", mime="text/csv")
    st.stop()
filename = (
    "ipl_batting_by_over.csv"
    if mode == "Batting"
    else "ipl_bowling_by_over.csv"
)
data = pd.read_csv(Path(__file__).with_name(filename))

player_scope = st.sidebar.radio(
    "Player Scope", ["All Players", "Individual Player"], index=0
)
individual_player = player_scope == "Individual Player"
player_column = "Batter" if mode == "Batting" else "Bowler"
selected_player = None
if individual_player:
    available_players = sorted(data[player_column].dropna().unique())
    selected_player = st.sidebar.selectbox(
        "Player", available_players, index=None, placeholder="Select a Player"
    )
    if selected_player is None:
        st.info("Select a player to view individual performance.")
        st.stop()

if mode == "Batting":
    statistical_views = [
        "Overall", "Season-by-Season", "Venue-by-Venue",
        "Opposition-by-Opposition", "Bowler-by-Bowler",
        "Position-by-Position",
    ]
else:
    statistical_views = [
        "Overall", "Season-by-Season", "Venue-by-Venue",
        "Opposition-by-Opposition", "Batter-by-Batter",
    ]
view = st.sidebar.radio("Statistical View", statistical_views)

breakdown_column = None
if view == "Venue-by-Venue":
    breakdown_column = "Venue"
elif view == "Opposition-by-Opposition":
    breakdown_column = "Opponent"
elif mode == "Batting" and view == "Bowler-by-Bowler":
    breakdown_column = "Bowler"
    data = pd.read_csv(Path(__file__).with_name("ipl_player_matchups_by_over.csv"))
elif mode == "Batting" and view == "Position-by-Position":
    breakdown_column = "Batting Position"
elif mode == "Bowling" and view == "Batter-by-Batter":
    breakdown_column = "Batter"
    data = pd.read_csv(Path(__file__).with_name("ipl_player_matchups_by_over.csv"))

data["Season"] = data["Season"].astype(str)
data["Date"] = pd.to_datetime(data["Date"], errors="coerce")
data["Innings Key"] = (
    data["Match"].astype(str) + "_" + data["Innings"].astype(str)
)

def season_start(season):
    match = re.search(r"\d{4}", str(season))
    return int(match.group()) if match else 0

seasons = sorted(
    data["Season"].dropna().unique(),
    key=season_start,
    reverse=True,
)
valid_dates = data["Date"].dropna()
if valid_dates.empty:
    st.info("No valid match dates are available for the selected data.")
    st.stop()

date_min = valid_dates.min().date()
date_max = valid_dates.max().date()
time_filter = st.sidebar.radio(
    "Time Filter", ["Season(s)", "Match Date Range"], index=0
)
if time_filter == "Season(s)":
    selected_seasons = st.sidebar.multiselect(
        "Season(s)", seasons, default=seasons
    )
    if not selected_seasons:
        st.info("Select a season to view available match data.")
        st.stop()
    start_date, end_date = date_min, date_max
else:
    selected_seasons = seasons
    st.sidebar.markdown("**Match Date Range**")
    start_date = st.sidebar.date_input(
        "Start Date",
        value=date_min,
        min_value=date_min,
        max_value=date_max,
    )
    end_date = st.sidebar.date_input(
        "End Date",
        value=date_max,
        min_value=start_date,
        max_value=date_max,
    )

over_choice = st.sidebar.selectbox(
    "Over Range",
    [
        "All Overs (1–20)",
        "Custom Range",
        "Powerplay (1–6)",
        "Middle Overs (7–15)",
        "Death Overs (16–20)",
    ],
)

if over_choice == "Custom Range":
    over_range = st.sidebar.slider(
        "Over Range", min_value=1, max_value=20, value=(1, 20)
    )
elif over_choice == "Powerplay (1–6)":
    over_range = (1, 6)
elif over_choice == "Middle Overs (7–15)":
    over_range = (7, 15)
elif over_choice == "Death Overs (16–20)":
    over_range = (16, 20)
else:
    over_range = (1, 20)

data = data[
    data["Season"].isin(selected_seasons)
    & data["Date"].dt.date.between(start_date, end_date)
    & data["Over"].between(over_range[0], over_range[1])
].copy()

innings_label = (
    "Batting Innings" if mode == "Batting" else "Bowling Innings"
)
innings_choice = st.sidebar.selectbox(
    innings_label,
    ["Any", "First Innings", "Second Innings"],
)
if innings_choice == "First Innings":
    data = data[data["Innings"] == 1]
elif innings_choice == "Second Innings":
    data = data[data["Innings"] == 2]

for label, column in [
    ("Team", "Team"),
    ("Opposition", "Opponent"),
    ("Venue", "Venue"),
]:
    if column in data.columns:
        choices = sorted(data[column].dropna().astype(str).unique())
        selected = st.sidebar.multiselect(label, choices)
        if selected:
            data = data[data[column].astype(str).isin(selected)]

if individual_player:
    data = data[data[player_column] == selected_player]

if mode == "Batting":
    positions = sorted(
        int(value)
        for value in data["Batting Position"].dropna().unique()
    )
    selected_positions = st.sidebar.multiselect(
        "Batting Position", positions
    )
    if selected_positions:
        data = data[data["Batting Position"].isin(selected_positions)]

if not individual_player:
    team_result = st.sidebar.selectbox(
        "Team Result", ["All Results", "Team Won", "Team Lost"]
    )
    if team_result == "Team Won":
        data = data[data["Team"] == data["Match Winner"]]
    elif team_result == "Team Lost":
        data = data[
            data["Match Winner"].notna()
            & data["Match Winner"].ne("")
            & data["Team"].ne(data["Match Winner"])
        ]

if data.empty:
    st.info("No records match those filters.")
    st.stop()

if mode == "Batting":
    minimum_runs = st.sidebar.number_input(
        "Minimum Runs Scored", min_value=0, value=0, step=1
    )
    minimum_balls_faced = st.sidebar.number_input(
        "Minimum Balls Faced", min_value=0, value=0, step=1
    )
else:
    minimum_wickets = st.sidebar.number_input(
        "Minimum Wickets Taken", min_value=0, value=0, step=1
    )
    minimum_balls_bowled = st.sidebar.number_input(
        "Minimum Balls Bowled", min_value=0, value=0, step=1
    )

if individual_player:
    chart_metrics = (
        [
            "Runs Scored", "Batting Average", "Strike Rate",
            "Boundary-Ball %", "Dot-Ball %",
        ]
        if mode == "Batting"
        else [
            "Wickets", "Bowling Average", "Economy Rate",
            "Bowling Strike Rate", "Dot-Ball %",
        ]
    )
    selected_chart_metric = st.sidebar.selectbox(
        "Chart Metric", chart_metrics
    )
elif mode == "Batting":
    selected_chart_metric = st.sidebar.selectbox(
        "Chart Metric",
        [
            "Runs Scored", "Batting Average", "Strike Rate",
            "Boundary-Ball %", "Dot-Ball %",
        ],
        index=1,
    )

group_columns = []
if not individual_player:
    group_columns.append(player_column)
if view == "Season-by-Season":
    group_columns.append("Season")
elif breakdown_column:
    group_columns.append(breakdown_column)
if individual_player and not group_columns:
    data["_Selected Player"] = selected_player
    group_columns.append("_Selected Player")

if mode == "Batting":
    table = (
        data.groupby(group_columns, as_index=False)
        .agg(
            Innings=("Innings Key", "nunique"),
            **{
                "Runs Scored": ("Runs Scored", "sum"),
                "Balls Faced": ("Balls Faced", "sum"),
                "Dismissals": ("Dismissals", "sum"),
                "4s": ("4s", "sum"),
                "6s": ("6s", "sum"),
                "Dot Balls": ("Dot Balls", "sum"),
            },
        )
    )

    table["Strike Rate"] = (
        100 * table["Runs Scored"]
        / table["Balls Faced"].replace(0, pd.NA)
    )
    table["Boundary-Ball %"] = (
        100 * (table["4s"] + table["6s"])
        / table["Balls Faced"].replace(0, pd.NA)
    )
    table["Dot-Ball %"] = (
        100 * table["Dot Balls"]
        / table["Balls Faced"].replace(0, pd.NA)
    )

    full_over_range = over_range == (1, 20)
    if full_over_range:
        table["Not Outs"] = table["Innings"] - table["Dismissals"]
        table["Batting Average"] = (
            table["Runs Scored"]
            / table["Dismissals"].replace(0, pd.NA)
        )
        innings_name = "Innings"
    else:
        table = table.rename(columns={"Innings": "Innings in Range"})
        table["Runs per Dismissal"] = (
            table["Runs Scored"]
            / table["Dismissals"].replace(0, pd.NA)
        )
        innings_name = "Innings in Range"

    table = table.rename(columns={player_column: "Player"})
    metrics = [
        innings_name, "Runs Scored", "Balls Faced", "Dismissals",
        "4s", "6s",
    ]
    if full_over_range:
        metrics += ["Not Outs", "Batting Average"]
    else:
        metrics += ["Runs per Dismissal"]
    metrics += ["Strike Rate", "Boundary-Ball %", "Dot-Ball %"]
    sort_column = "Runs Scored"

else:
    table = (
        data.groupby(group_columns, as_index=False)
        .agg(
            **{
                "Bowling Innings": ("Innings Key", "nunique"),
                "Runs Conceded": ("Runs Conceded", "sum"),
                "Balls Bowled": ("Balls Bowled", "sum"),
                "Wickets": ("Wickets", "sum"),
                "Dot Balls": ("Dot Balls", "sum"),
                    },
        )
    )

    table["Overs Bowled"] = table["Balls Bowled"].apply(
        lambda balls: f"{int(balls) // 6}.{int(balls) % 6}"
    )
    table["Bowling Average"] = (
        table["Runs Conceded"]
        / table["Wickets"].replace(0, pd.NA)
    )
    table["Economy Rate"] = (
        6 * table["Runs Conceded"]
        / table["Balls Bowled"].replace(0, pd.NA)
    )
    table["Bowling Strike Rate"] = (
        table["Balls Bowled"]
        / table["Wickets"].replace(0, pd.NA)
    )
    table["Dot-Ball %"] = (
        100 * table["Dot Balls"]
        / table["Balls Bowled"].replace(0, pd.NA)
    )

    table = table.rename(columns={player_column: "Player"})
    metrics = [
        "Bowling Innings", "Overs Bowled", "Balls Bowled",
        "Runs Conceded", "Wickets", "Bowling Average",
        "Economy Rate", "Bowling Strike Rate", "Dot-Ball %",
    ]
    sort_column = "Wickets"

if mode == "Batting":
    table = table[
        (table["Runs Scored"] >= minimum_runs)
        & (table["Balls Faced"] >= minimum_balls_faced)
    ]
else:
    table = table[
        (table["Wickets"] >= minimum_wickets)
        & (table["Balls Bowled"] >= minimum_balls_bowled)
    ]

if table.empty:
    st.info("No players meet the selected minimum thresholds.")
    st.stop()

table = table.sort_values(sort_column, ascending=False)

if view == "Season-by-Season":
    table = table.sort_values(["Season", sort_column], ascending=[False, False])

columns = []
if view == "Season-by-Season":
    columns.append("Season")
elif view == "Venue-by-Venue":
    columns.append("Venue")
elif view == "Opposition-by-Opposition":
    table = table.rename(columns={"Opponent": "Opposition"})
    columns.append("Opposition")
elif breakdown_column == "Batting Position":
    columns.append("Batting Position")
elif breakdown_column == "Bowler":
    columns.append("Bowler")
elif breakdown_column == "Batter":
    columns.append("Batter")
if not individual_player:
    columns.append("Player")
columns += metrics
table = table[columns].round(2)

if individual_player:
    st.subheader(f"{selected_player} — {mode} performance")
elif mode == "Batting":
    st.subheader("Batting Leaderboard")
    st.caption(
        "Compare batters by runs, batting average, strike rate and other selected batting metrics."
    )
else:
    st.subheader("Bowling Leaderboard")
    st.caption(
        "Compare bowlers by wickets, bowling average, economy rate and other selected bowling metrics."
    )
rate_columns = [
    "Batting Average", "Runs per Dismissal", "Strike Rate",
    "Boundary-Ball %", "Dot-Ball %", "Bowling Average",
    "Economy Rate", "Bowling Strike Rate",
]
formatters = {
    column: "{:.2f}"
    for column in rate_columns
    if column in table.columns
}
if view in ("Bowler-by-Bowler", "Batter-by-Batter"):
    st.dataframe(
        table,
        use_container_width=True,
        hide_index=True,
    )
else:
    st.dataframe(
        table.style.format(formatters, na_rep="—"),
        use_container_width=True,
        hide_index=True,
    )
st.download_button(
    "Download table as CSV",
    data=table.to_csv(
        index=False, float_format="%.2f"
    ).encode("utf-8"),
    file_name=f"ipl_{mode.lower()}_stats.csv",
    mime="text/csv",
)

if individual_player:
    def aggregate_chart(source_data, dimension):
        if mode == "Batting":
            chart_data = source_data.groupby(dimension, as_index=False).agg(
                **{
                    "Runs Scored": ("Runs Scored", "sum"),
                    "Balls Faced": ("Balls Faced", "sum"),
                    "Dismissals": ("Dismissals", "sum"),
                    "4s": ("4s", "sum"),
                    "6s": ("6s", "sum"),
                    "Dot Balls": ("Dot Balls", "sum"),
                }
            )
            chart_data["Batting Average"] = (
                chart_data["Runs Scored"]
                / chart_data["Dismissals"].replace(0, pd.NA)
            )
            chart_data["Strike Rate"] = (
                100 * chart_data["Runs Scored"]
                / chart_data["Balls Faced"].replace(0, pd.NA)
            )
            chart_data["Boundary-Ball %"] = (
                100 * (chart_data["4s"] + chart_data["6s"])
                / chart_data["Balls Faced"].replace(0, pd.NA)
            )
            chart_data["Dot-Ball %"] = (
                100 * chart_data["Dot Balls"]
                / chart_data["Balls Faced"].replace(0, pd.NA)
            )
        else:
            chart_data = source_data.groupby(dimension, as_index=False).agg(
                **{
                    "Wickets": ("Wickets", "sum"),
                    "Runs Conceded": ("Runs Conceded", "sum"),
                    "Balls Bowled": ("Balls Bowled", "sum"),
                    "Dot Balls": ("Dot Balls", "sum"),
                }
            )
            chart_data["Bowling Average"] = (
                chart_data["Runs Conceded"]
                / chart_data["Wickets"].replace(0, pd.NA)
            )
            chart_data["Economy Rate"] = (
                6 * chart_data["Runs Conceded"]
                / chart_data["Balls Bowled"].replace(0, pd.NA)
            )
            chart_data["Bowling Strike Rate"] = (
                chart_data["Balls Bowled"]
                / chart_data["Wickets"].replace(0, pd.NA)
            )
            chart_data["Dot-Ball %"] = (
                100 * chart_data["Dot Balls"]
                / chart_data["Balls Bowled"].replace(0, pd.NA)
            )
        return chart_data

    seasonal_chart = aggregate_chart(data, "Season").sort_values(
        "Season", key=lambda values: values.map(season_start)
    )
    phase_data = data.copy()
    phase_data["Phase"] = phase_data["Over"].map(
        lambda over: "Powerplay" if over <= 6
        else "Middle Overs" if over <= 15
        else "Death Overs"
    )
    phase_chart = aggregate_chart(phase_data, "Phase")
    phase_order = ["Powerplay", "Middle Overs", "Death Overs"]
    phase_chart["Phase"] = pd.Categorical(
        phase_chart["Phase"], categories=phase_order, ordered=True
    )
    phase_chart = phase_chart.sort_values("Phase")

    st.subheader(f"{selected_chart_metric} — Season-by-Season")
    st.line_chart(
        seasonal_chart.set_index("Season")[[selected_chart_metric]],
        y_label=selected_chart_metric,
    )
    st.subheader(f"{selected_chart_metric} — By Phase")
    st.bar_chart(
        phase_chart.set_index("Phase")[[selected_chart_metric]],
        y_label=selected_chart_metric,
    )

    innings_chart = aggregate_chart(data, "Innings")
    if mode == "Batting":
        innings_labels = {1: "Batting First", 2: "Chasing"}
        innings_order = ["Batting First", "Chasing"]
        innings_title = "Batting First vs Chasing"
    else:
        innings_labels = {1: "Bowling First", 2: "Defending a Target"}
        innings_order = ["Bowling First", "Defending a Target"]
        innings_title = "Bowling First vs Defending a Target"
    innings_chart["Innings Context"] = innings_chart["Innings"].map(innings_labels)
    innings_chart["Innings Context"] = pd.Categorical(
        innings_chart["Innings Context"], categories=innings_order, ordered=True
    )
    innings_chart = innings_chart.sort_values("Innings Context")
    st.subheader(f"{selected_chart_metric} — {innings_title}")
    st.bar_chart(
        innings_chart.set_index("Innings Context")[[selected_chart_metric]],
        y_label=selected_chart_metric,
    )

    if "Match Winner" in data.columns:
        result_data = data[
            data["Match Winner"].notna() & data["Match Winner"].ne("")
        ].copy()
        result_data["Team Result"] = "Team Lost"
        result_data.loc[
            result_data["Team"] == result_data["Match Winner"], "Team Result"
        ] = "Team Won"
        result_chart = aggregate_chart(result_data, "Team Result")
        result_order = ["Team Won", "Team Lost"]
        result_chart["Team Result"] = pd.Categorical(
            result_chart["Team Result"], categories=result_order, ordered=True
        )
        result_chart = result_chart.sort_values("Team Result")
        st.subheader(f"{selected_chart_metric} — Performance by Match Result")
        st.bar_chart(
            result_chart.set_index("Team Result")[[selected_chart_metric]],
            y_label=selected_chart_metric,
        )

    for dimension, chart_title in [
        ("Venue", "Performance by Venue"),
        ("Opponent", "Performance by Opposition"),
    ]:
        if dimension in data.columns:
            dimension_chart = aggregate_chart(data, dimension)
            dimension_chart = dimension_chart.sort_values(
                selected_chart_metric, ascending=False, na_position="last"
            )
            st.subheader(f"{selected_chart_metric} — {chart_title}")
            st.bar_chart(
                dimension_chart.set_index(dimension)[[selected_chart_metric]],
                y_label=selected_chart_metric,
            )

    if (
        mode == "Batting"
        and "Batting Position" in data.columns
    ):
        position_chart = aggregate_chart(data, "Batting Position").sort_values(
            "Batting Position"
        )
        if not position_chart.empty:
            st.subheader(f"{selected_chart_metric} — Performance by Batting Position")
            st.bar_chart(
                position_chart.set_index("Batting Position")[[selected_chart_metric]],
                y_label=selected_chart_metric,
            )
elif (
    mode == "Batting"
    and "Batting Position" in data.columns
):
    qualified_players = set(table["Player"].dropna().astype(str))
    position_source = data[data["Batter"].astype(str).isin(qualified_players)]
    if view == "Position-by-Position":
        qualified_player_positions = set(
            zip(
                table["Player"].astype(str),
                table["Batting Position"].astype(str),
            )
        )
        data_position_keys = pd.Series(
            list(
                zip(
                    data["Batter"].astype(str),
                    data["Batting Position"].astype(str),
                )
            ),
            index=data.index,
        )
        position_source = data[data_position_keys.isin(qualified_player_positions)]
    position_chart = position_source.groupby(
        "Batting Position", as_index=False
    ).agg(
        **{
            "Runs Scored": ("Runs Scored", "sum"),
            "Balls Faced": ("Balls Faced", "sum"),
            "Dismissals": ("Dismissals", "sum"),
            "4s": ("4s", "sum"),
            "6s": ("6s", "sum"),
            "Dot Balls": ("Dot Balls", "sum"),
        }
    )
    position_chart["Batting Average"] = (
        position_chart["Runs Scored"]
        / position_chart["Dismissals"].replace(0, pd.NA)
    )
    position_chart["Strike Rate"] = (
        100 * position_chart["Runs Scored"]
        / position_chart["Balls Faced"].replace(0, pd.NA)
    )
    position_chart["Boundary-Ball %"] = (
        100 * (position_chart["4s"] + position_chart["6s"])
        / position_chart["Balls Faced"].replace(0, pd.NA)
    )
    position_chart["Dot-Ball %"] = (
        100 * position_chart["Dot Balls"]
        / position_chart["Balls Faced"].replace(0, pd.NA)
    )
    position_chart = position_chart.sort_values("Batting Position")
    if not position_chart.empty:
        st.subheader(f"{selected_chart_metric} — Performance by Batting Position")
        st.caption(
            "Aggregated across players who meet the selected minimum thresholds."
        )
        st.bar_chart(
            position_chart.set_index("Batting Position")[[selected_chart_metric]],
            y_label=selected_chart_metric,
        )

