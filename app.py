from pathlib import Path
import pandas as pd
import streamlit as st
from analytics import load, aggregate, load_matches, conventional_aggregate, BAT, BOWL, OVERALL, CONV_BAT, CONV_BOWL, BAT_LABELS

st.set_page_config(page_title='IPL Impact Analytics', layout='wide')
st.title('IPL Impact Analytics')
st.caption('2008–2026 · ESPNcricinfo Smart Stats and Cricsheet conventional statistics')

@st.cache_data
def season_data():
    return load()

@st.cache_data
def match_data():
    return load_matches()

try:
    d=season_data()
except (OSError, ValueError, KeyError) as e:
    st.error(f'Cannot load season_stats.csv: {e}. Upload the project files to the repository root.')
    st.stop()

root=Path(__file__).parent
has_matches=all((root/name).is_file() for name in ['match_stats.csv.gz','appearances.csv.gz'])
with st.sidebar:
    st.header('Filters')
    mode=st.radio('Data view',['Season & Career Impact']+(['Match-filtered Conventional Stats'] if has_matches else []))
    by=st.radio('View',['Overall','By Season'])=='By Season'
    years=st.multiselect('Season(s)', sorted(d.Season.unique(),reverse=True),placeholder='All seasons')
    teams=st.multiselect('Team(s)', sorted(d.Team.unique()),placeholder='All teams')
    players=st.multiselect('Player(s)',sorted(d.Player.unique()),placeholder='All players')
    minimum=st.number_input('Minimum matches',min_value=0,value=0,step=1)
    st.caption('Leave selections empty to include all.')
    if not has_matches:
        st.caption('Match explorer unavailable: upload both match_stats.csv.gz and appearances.csv.gz.')

ids=d.loc[d.Player.isin(players),'ID']
def common(frame):
    if years: frame=frame[frame.Season.isin(years)]
    if teams: frame=frame[frame.Team.isin(teams)]
    if players: frame=frame[frame.ID.isin(ids)]
    return frame

match_mode=mode.startswith('Match')
f=common(d)
if match_mode:
    try:
        m,ap=match_data()
    except (OSError,ValueError,KeyError) as e:
        st.error(f'Cannot read match data: {e}. Select Season & Career Impact to continue.')
        st.stop()
    m,ap=common(m),common(ap)
    with st.sidebar:
        opposition=st.multiselect('Opposition(s)',sorted(ap.Opposition.unique()))
        venue=st.multiselect('Venue(s)',sorted(ap.Venue.unique()))
        stage=st.selectbox('Stage',['All matches','League only','Playoffs only','Final only'])
        innings=st.selectbox('Innings',['Both','1st innings','2nd innings'])
        use_dates=st.checkbox('Filter by date',value=False)
        dates=()
        if use_dates and not ap.empty:
            lo=pd.Timestamp(ap.Date.min()).date(); hi=pd.Timestamp(ap.Date.max()).date()
            dates=st.date_input('Date range',value=(lo,hi),key='match_dates')
    def match_filter(frame):
        if opposition:frame=frame[frame.Opposition.isin(opposition)]
        if venue:frame=frame[frame.Venue.isin(venue)]
        if stage=='League only':frame=frame[frame.Stage.eq('League')]
        elif stage=='Playoffs only':frame=frame[frame.Stage.ne('League')]
        elif stage=='Final only':frame=frame[frame.Stage.eq('Final')]
        if isinstance(dates,(tuple,list)) and len(dates)==2:
            frame=frame[frame.Date.between(str(dates[0]),str(dates[1]))]
        return frame
    m,ap=match_filter(m),match_filter(ap)
    if innings!='Both':m=m[m.Innings.eq(1 if innings.startswith('1') else 2)]
    def get_aggregate(season_view,selected=None):
        mm,aa=m,ap
        if selected is not None:
            mm=mm[mm.ID.isin(selected)];aa=aa[aa.ID.isin(selected)]
        return conventional_aggregate(mm,aa,d,season_view)
    st.caption('Match filters apply to conventional stats only. Matches count appearances in selected games, even if the player did not bat or bowl in the selected innings.')
else:
    def get_aggregate(season_view,selected=None):
        ff=f if selected is None else f[f.ID.isin(selected)]
        return aggregate(ff,season_view)

a=get_aggregate(by)
a=a[a.Matches>=minimum]

RATE_COLS={'Average','Strike Rate','Bowling Average','Bowling SR','Economy','Balls per Boundary'}
LOWER={'Bowling Average','Bowling SR','Economy','Balls per Boundary'}
LABELS={'Batting Innings':'Innings','Bowling Innings':'Innings','Bowling Average':'Average','Bowling SR':'Strike Rate','HS':'Highest Score','BBI':'Best Bowling'}
def show_table(q,kind,key,download=True):
    cfg={}
    for col in q:
        label=BAT_LABELS.get(col,col) if kind=='Batting' else LABELS.get(col,col) if kind=='Bowling' else col
        if col in RATE_COLS or 'Impact' in col or col.startswith('Smart'):
            cfg[col]=st.column_config.NumberColumn(label,format='%.2f')
        elif pd.api.types.is_numeric_dtype(q[col]):
            cfg[col]=st.column_config.NumberColumn(label,format='%d')
        else:cfg[col]=st.column_config.TextColumn(label)
    st.dataframe(q,hide_index=True,column_config=cfg,use_container_width=True,height=600)
    if download:
        exported=q.rename(columns=BAT_LABELS) if kind=='Batting' else q
        st.download_button('Download CSV',exported.to_csv(index=False).encode(),file_name=key+'.csv',mime='text/csv',key=key+'download')

def leaderboard(kind,columns,default):
    q=a.copy(); key=('match' if match_mode else 'season')+kind
    if kind in ['Batting','Bowling']:
        bat=kind=='Batting'; inn='Batting Innings' if bat else 'Bowling Innings'; count='Runs' if bat else 'Wickets'; balls='Balls Faced' if bat else 'Balls Bowled'
        x,y,z=st.columns(3)
        mi=x.number_input('Minimum innings',min_value=0,value=0,step=1,key=key+'inn')
        mr=y.number_input('Minimum '+count.lower(),min_value=0,value=0,step=1,key=key+'count')
        mb=z.number_input('Minimum '+balls.lower(),min_value=0,value=0,step=1,key=key+'balls')
        q=q[(q[inn]>0)&(q[inn]>=mi)&(q[count]>=mr)&(q[balls]>=mb)]
    options=[c for c in columns if c not in ['Season','Player','Team','Overs','BBI'] and c in q]
    x,y=st.columns(2)
    sort=x.selectbox('Rank by',options,index=options.index(default),key=key+'sort',format_func=lambda c: BAT_LABELS.get(c,c) if kind=='Batting' else LABELS.get(c,c) if kind=='Bowling' else c)
    order=y.selectbox('Order',['Highest first','Lowest first'],index=int(sort in LOWER),key=key+sort+'order')
    if q.empty:
        st.info('No records match these filters.');return
    q=q.sort_values([sort,'Player'],ascending=[order=='Lowest first',True],na_position='last')
    q=q[columns].reset_index(drop=True);q.insert(0,'Rank',q.index+1)
    st.caption(f'{len(q):,} records')
    show_table(q,kind,key)

if match_mode:
    bat_tab,bowl_tab,comparison,method=st.tabs(['Batting','Bowling','Player Comparison','Data & Methodology'])
else:
    overall_tab,bat_tab,bowl_tab,comparison,method=st.tabs(['Overall Impact','Batting','Bowling','Player Comparison','Data & Methodology'])
    with overall_tab:leaderboard('Overall',OVERALL,'Total Impact')
with bat_tab:leaderboard('Batting',CONV_BAT if match_mode else BAT,'Runs' if match_mode else 'Batting Impact')
with bowl_tab:leaderboard('Bowling',CONV_BOWL if match_mode else BOWL,'Wickets' if match_mode else 'Bowling Impact')
with comparison:
    options=sorted(a.Player.unique())
    names=st.multiselect('Compare players',options,default=[p for p in players if p in options],key=mode+'compare')
    if names:
        selected=d.loc[d.Player.isin(names),'ID']
        history=get_aggregate(True,selected); career=get_aggregate(False,selected)
        metrics=['Runs','Average','Strike Rate','100s','50s','Wickets','Bowling Average','Bowling SR','Economy']
        if not match_mode:metrics+=['Smart Runs','Smart Wickets','Batting Impact','Batting Impact/100B','Batting Impact/Innings','Bowling Impact','Bowling Impact/100B','Bowling Impact/Innings','Total Impact','Total Impact/100B','Total Impact/Innings']
        metric=st.selectbox('Metric',metrics,index=0 if match_mode else metrics.index('Total Impact'),key=mode+'metric')
        if not history.empty:
            chart=history.pivot_table(index='Season',columns='Player',values=metric)
            if not chart.empty:st.line_chart(chart)
        columns=['Player','Matches','Runs','Average','Strike Rate','100s','50s','Wickets','Bowling Average','Bowling SR','Economy']
        if not match_mode:columns+=['Batting Impact','Batting Impact/100B','Batting Impact/Innings','Bowling Impact','Bowling Impact/100B','Bowling Impact/Innings','Total Impact','Total Impact/100B','Total Impact/Innings']
        st.subheader('Combined selected seasons')
        show_table(career[columns],'Overall','careercomparison',False)
        st.subheader('Season by season')
        show_table(history[['Season']+columns].sort_values(['Player','Season']),'Overall','seasoncomparison',False)
    else:st.info('Select players to compare.')
with method:
    st.markdown('''**Sources:** ESPNcricinfo Smart Stats (supplied API export); [Cricsheet](https://cricsheet.org/) and its [Register](https://cricsheet.org/register/). Contains information from Cricsheet made available under the [ODC Attribution License](https://opendatacommons.org/licenses/by/1-0/).

**Smart Runs / Smart Wickets:** context-weighted runs and wickets from ESPNcricinfo. They are not actual runs/wickets. Impact values are the supplied totals; per-innings rates use API innings counts. Impact/100B is 100 × Impact divided by balls faced (batting) or legal balls bowled (bowling), using Cricsheet denominators. Overall rates divide Total Impact by combined batting and bowling balls or innings, counting each discipline separately. Per-100-ball rates are blank for selections with unresolved source discrepancies or zero balls. These rates are derived, not official ESPNcricinfo metrics. Total Impact may differ slightly from summed components due to source rounding.

**Conventional statistics:** calculated from normal innings, excluding super overs and the abandoned/replayed PBKS–DC game (May 8, 2025). Career averages and strike rates use summed numerators and denominators. Overs use cricket notation. Undefined rates appear blank. Highest score and best bowling use the best individual innings, not sums. The match explorer uses recorded appearances; season view uses API match counts. Match-level Smart Stats are not available. No API calls are made. Keep the app and repository private until redistribution permission is confirmed.''')
    bad=d[d['Conventional coverage']!='Matched totals']
    st.subheader('Source audit')
    st.caption(f'{len(bad)} unresolved player-season differences; official Smart Stats remain unchanged.')
    st.dataframe(bad[['Season','Player','Team','Audit note']],hide_index=True,use_container_width=True)
    st.caption('Shubham Dubey (2025): the match appearance archive counts nine matches; the API counts eight. The two views use their respective source counts.')
