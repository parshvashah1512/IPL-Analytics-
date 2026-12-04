import pandas as pd
import streamlit as st

st.set_page_config(page_title="IPL Player Analytics", page_icon="🏏", layout="wide")

BATTING_FILE = "ipl_batting_by_over.csv"
BOWLING_FILE = "ipl_bowling_by_over.csv"


@st.cache_data

def load_csv(path):
    return pd.read_csv(path)


def find_column(df, names, required=True):
    """Return the actual column name matching one of the supplied names."""
    lookup = {str(col).strip().casefold(): col for col in df.columns}
    for name in names:
        if name.casefold() in lookup:
            return lookup[name.casefold()]
    if required:
        raise ValueError(
            f"Could not find a required column. Expected one of: {', '.join(names)}. "
            f"Available columns: {', '.join(map(str, df.columns))}"
        )
    return None


def prepare_data(df, kind):
    """Standardize the exported CSV headers while keeping the source file unchanged."""
    aliases = {
        "Season": ["Season"],
        "Date": ["Date", "Match Date"],
        "Match": ["Match", "Match ID", "Match_Id"],
        "Innings": ["Innings", "Innings Number"],
        "Team": ["Team", "Batting Team", "Bowling Team"],
        "Opponent": ["Opponent", "Opposition"],
        "Over": ["Over", "Over Number"],
    }
    if kind == "Batting":
        aliases.update({
            "Player": ["Batter", "Player"],
            "Runs": ["Runs Scored", "Runs"],
            "Balls": ["Balls Faced", "Balls"],
            "Dismissals": ["Dismissals", "Outs"],
            "Fours": ["4s", "Fours"],
            "Sixes": ["6s", "Sixes"],
            "Dot Balls": ["Dot Balls", "Dots"],
            "Batting Position": ["Batting Position", "Position"],
        })
    else:
        aliases.update({
            "Player": ["Bowler", "Player"],
            "Runs": ["Runs Conceded", "Runs"],
            "Balls": ["Balls Bowled", "Legal Balls", "Balls"],
            "Wickets": ["Wickets"],
            "Dot Balls": ["Dot Balls", "Dots"],
        })

    out = pd.DataFrame(index=df.index)
    for standard, candidates in aliases.items():
        optional = standard in {"Fours", "Sixes", "Dot Balls", "Batting Position"}
        source = find_column(df, candidates, required=not optional)
        if source is not None:
            out[standard] = df[source]
        elif standard in {"Fours", "Sixes", "Dot Balls"}:
            out[standard] = 0

    out["Season"] = out["Season"].astype(str)
    out["Player"] = out["Player"].fillna("Unknown").astype(str)
    for col in ["Innings", "Over"]:
        out[col] = pd.to_numeric(out[col], errors="coerce")
    for col in ["Runs", "Balls", "Dismissals", "Wickets", "Fours", "Sixes", "Dot Balls", "Batting Position"]:
        if col in out.columns:
            out[col] = pd.to_numeric(out[col], errors="coerce").fillna(0)

    out["Date"] = pd.to_datetime(out["Date"], errors="coerce")
    out["Match"] = out["Match"].astype(str)
    out["Team"] = out["Team"].fillna("Unknown").astype(str)
    out["Opponent"] = out["Opponent"].fillna("Unknown").astype(str)
    return out


def season_start(value):
    digits = "".join(ch for ch in str(value)[:4] if ch.isdigit())
    return int(digits) if digits else 0


def get_over_bounds():
    preset = st.sidebar.selectbox(
        "Overs",
        ["All Overs", "Powerplay (1–6)", "Middle Overs (7–15)", "Death Overs (16–20)", "Custom Range"],
    )
    ranges = {
        "All Overs": (1, 20),
        "Powerplay (1–6)": (1, 6),
        "Middle Overs (7–15)": (7, 15),
        "Death Overs (16–20)": (16, 20),
    }
    if preset == "Custom Range":
        return st.sidebar.slider("Over Range", 1, 20, (1, 20))
    return ranges[preset]


def summarize(df, kind, by_season):
    group_cols = (["Season"] if by_season else []) + ["Player"]
    inning_keys = group_cols + ["Match", "Innings"]
    innings = df[inning_keys].drop_duplicates().groupby(group_cols, dropna=False).size().rename("Innings")

    totals = df.groupby(group_cols, dropna=False).agg(
        Runs=("Runs", "sum"),
        Balls=("Balls", "sum"),
        Dot_Balls=("Dot Balls", "sum"),
    )
    result = totals.join(innings)

    if kind == "Batting":
        extras = df.groupby(group_cols, dropna=False).agg(
            Dismissals=("Dismissals", "sum"),
            Fours=("Fours", "sum"),
            Sixes=("Sixes", "sum"),
        )
        result = result.join(extras)
        result["Batting Average"] = result["Runs"].div(result["Dismissals"].replace(0, pd.NA))
        result["Strike Rate"] = result["Runs"].mul(100).div(result["Balls"].replace(0, pd.NA))
        result["Boundary Balls"] = result["Fours"] + result["Sixes"]
        result["Dot-Ball %"] = result["Dot_Balls"].mul(100).div(result["Balls"].replace(0, pd.NA))
        result["Boundary-Ball %"] = result["Boundary Balls"].mul(100).div(result["Balls"].replace(0, pd.NA))
        result = result.rename(columns={"Runs": "Runs Scored", "Balls": "Balls Faced", "Dot_Balls": "Dot Balls"})
        if "Batting Position" in df.columns:
            positions = df.groupby(group_cols, dropna=False)["Batting Position"].min().rename("Usual Batting Position")
            result = result.join(positions)
        columns = (["Season"] if by_season else []) + ["Player", "Innings", "Runs Scored", "Balls Faced", "Dismissals", "Fours", "Sixes", "Boundary Balls", "Dot Balls", "Batting Average", "Strike Rate", "Dot-Ball %", "Boundary-Ball %"]
        if "Usual Batting Position" in result.columns:
            columns.append("Usual Batting Position")
        result = result.reset_index()
        sort_col = "Runs Scored"
    else:
        extras = df.groupby(group_cols, dropna=False).agg(Wickets=("Wickets", "sum"))
        result = result.join(extras)
        result["Bowling Average"] = result["Runs"].div(result["Wickets"].replace(0, pd.NA))
        result["Economy Rate"] = result["Runs"].mul(6).div(result["Balls"].replace(0, pd.NA))
        result["Bowling Strike Rate"] = result["Balls"].div(result["Wickets"].replace(0, pd.NA))
        result["Dot-Ball %"] = result["Dot_Balls"].mul(100).div(result["Balls"].replace(0, pd.NA))
        result = result.rename(columns={"Runs": "Runs Conceded", "Balls": "Balls Bowled", "Dot_Balls": "Dot Balls"})
        result = result.reset_index()
        columns = (["Season"] if by_season else []) + ["Player", "Innings", "Runs Conceded", "Balls Bowled", "Wickets", "Bowling Average", "Economy Rate", "Bowling Strike Rate", "Dot-Ball %"]
        sort_col = "Wickets"

    result = result[columns]
    result["_SeasonSort"] = result["Season"].map(season_start) if by_season else 0
    result = result.sort_values(["_SeasonSort", sort_col], ascending=[False, False], kind="stable")
    return result.drop(columns="_SeasonSort").reset_index(drop=True)


def show_table(table, kind):
    rate_columns = [
        col for col in ["Batting Average", "Strike Rate", "Dot-Ball %", "Boundary-Ball %", "Bowling Average", "Economy Rate", "Bowling Strike Rate"]
        if col in table.columns
    ]
    number_format = {col: "{:.2f}" for col in rate_columns}
    # This is the only table-render call; each results table appears once.
    st.dataframe(
        table.style.format(number_format, na_rep="—"),
        use_container_width=True,
        hide_index=True,
    )


st.title("IPL Player Analytics")
st.caption("Explore batting and bowling performance by season, opponent, innings, venue, and over range.")

mode = st.sidebar.radio("Statistics", ["Batting", "Bowling"])
source_file = BATTING_FILE if mode == "Batting" else BOWLING_FILE

try:
    raw = load_csv(source_file)
    data = prepare_data(raw, mode)
except FileNotFoundError:
    st.error(f"Could not find {source_file}. Keep it in the same GitHub repository folder as streamlit_app.py.")
    st.stop()
except Exception as exc:
    st.error(f"The data file could not be read: {exc}")
    st.stop()

st.sidebar.header("Filters")
by_season = st.sidebar.checkbox("Show Season-by-Season", value=False)

seasons = sorted(data["Season"].dropna().unique(), key=season_start, reverse=True)
selected_seasons = st.sidebar.multiselect("Season", seasons, default=seasons)
if selected_seasons:
    data = data[data["Season"].isin(selected_seasons)]

valid_dates = data["Date"].dropna()
if not valid_dates.empty:
    start_default = valid_dates.min().date()
    end_default = valid_dates.max().date()
    chosen_dates = st.sidebar.date_input("Date Range", value=(start_default, end_default))
    if isinstance(chosen_dates, tuple) and len(chosen_dates) == 2:
        start_date, end_date = chosen_dates
        data = data[data["Date"].dt.date.between(start_date, end_date)]

low_over, high_over = get_over_bounds()
data = data[data["Over"].between(low_over, high_over)]

innings_choice = st.sidebar.selectbox("Innings", ["All Innings", "Batting First", "Batting Second"])
if innings_choice == "Batting First":
    data = data[data["Innings"] == 1]
elif innings_choice == "Batting Second":
    data = data[data["Innings"] == 2]

teams = sorted(data["Team"].dropna().unique())
selected_teams = st.sidebar.multiselect("Team", teams)
if selected_teams:
    data = data[data["Team"].isin(selected_teams)]

opponents = sorted(data["Opponent"].dropna().unique())
selected_opponents = st.sidebar.multiselect("Opponent", opponents)
if selected_opponents:
    data = data[data["Opponent"].isin(selected_opponents)]

if "Venue" in raw.columns:
    venue_col = find_column(raw, ["Venue"], required=False)
    if venue_col:
        venue_map = raw[[find_column(raw, ["Match", "Match ID", "Match_Id"]), venue_col]].copy()
        venue_map.columns = ["Match", "Venue"]
        venue_map["Match"] = venue_map["Match"].astype(str)
        data = data.merge(venue_map.drop_duplicates("Match"), on="Match", how="left")
        venues = sorted(data["Venue"].dropna().astype(str).unique())
        selected_venues = st.sidebar.multiselect("Venue", venues)
        if selected_venues:
            data = data[data["Venue"].astype(str).isin(selected_venues)]

players = sorted(data["Player"].dropna().unique())
selected_players = st.sidebar.multiselect("Player", players)
if selected_players:
    data = data[data["Player"].isin(selected_players)]

if mode == "Batting" and "Batting Position" in data.columns:
    positions = sorted(pd.to_numeric(data["Batting Position"], errors="coerce").dropna().astype(int).unique())
    selected_positions = st.sidebar.multiselect("Batting Position", positions)
    if selected_positions:
        data = data[data["Batting Position"].isin(selected_positions)]

if data.empty:
    st.info("No records match these filters. Try widening the season, date, or over range.")
    st.stop()

summary = summarize(data, mode, by_season)

# Qualification slider applies to each displayed row (player, or player-season).
qualification_col = "Runs Scored" if mode == "Batting" else "Wickets"
qualification_label = "Minimum Runs" if mode == "Batting" else "Minimum Wickets"
maximum_qualification = int(summary[qualification_col].max()) if not summary.empty else 0
slider_max = max(1, maximum_qualification)
slider_step = 50 if mode == "Batting" else 1
minimum_qualification = st.sidebar.slider(
    qualification_label,
    min_value=0,
    max_value=slider_max,
    value=0,
    step=slider_step,
    help=(
        "Keep only players whose total meets this minimum in the selected filters. "
        "With Season-by-Season enabled, the threshold applies separately to each player-season row."
    ),
)
summary = summary[summary[qualification_col] >= minimum_qualification].reset_index(drop=True)

col1, col2, col3 = st.columns(3)
col1.metric("Players", f"{summary['Player'].nunique():,}")
col2.metric("Innings", f"{data[['Match', 'Innings']].drop_duplicates().shape[0]:,}")
col3.metric("Overs Selected", f"{low_over}–{high_over}")

st.subheader(f"{mode} Statistics")
st.caption("Rate statistics are shown to two decimal places. For batting, Dot-Ball % and Boundary-Ball % are both calculated per ball faced; together they cannot exceed 100% when the source counts are valid. Balls Bowled counts legal deliveries, the standard denominator for bowling rates.")
show_table(summary, mode)

csv = summary.to_csv(index=False).encode("utf-8")
st.download_button(
    "Download Table as CSV",
    data=csv,
    file_name=f"ipl_{mode.lower()}_stats.csv",
    mime="text/csv",
)
