from analytics import *

def test():
    d=load();m,a=load_matches()
    assert len(d)==3354 and d.ID.nunique()==809 and d.Season.nunique()==19
    assert not d.duplicated(['ID','Team','Season']).any()
    assert (d['Conventional coverage']!='Matched totals').sum()==3
    assert 1473495 not in set(m.Match) and 1473495 not in set(a.Match)
    k=enrich(aggregate(d[d.Player=='Virat Kohli'])).iloc[0]
    assert k.Runs==9336 and abs(k['Total Impact']-8311.50)<.001
    assert abs(k.Average-k.Runs/k.Dismissals)<1e-8
    assert abs(k['Batting Impact/100B']-100*k['Batting Impact']/k['Balls Faced'])<1e-8
    assert abs(k['Bowling Impact/100B']-100*k['Bowling Impact']/k['Balls Bowled'])<1e-8
    assert abs(k['Total Impact/100B']-100*k['Total Impact']/(k['Balls Faced']+k['Balls Bowled']))<1e-8
    assert abs(k['Total Impact/Innings']-k['Total Impact']/(k['ESPN Batting Innings']+k['ESPN Bowling Innings']))<1e-8
    assert not any('Impact/Match' in c for c in k.index)
    bad=aggregate(d[d['Conventional coverage']!='Matched totals'])
    assert bad['Total Impact/100B'].isna().all()
    assert ['Rank']+[BAT_LABELS.get(c,c) for c in BAT]==['Rank','Player','Team','Season','Matches','Innings','Runs','Balls','Dismissals','Average','Strike Rate','Balls/Boundary','Smart Runs','Batting Impact','Impact/Innings','Impact/100 Balls']
    assert abs(k['Balls per Boundary']-k['Balls Faced']/(k['4s']+k['6s']))<1e-8
    assert set(BAT).issubset(aggregate(d.iloc[:0]).columns)
    assert aggregate(d.iloc[:0]).empty
    p=conventional_aggregate(m[m.Season==2025],a[a.Season==2025],d)
    assert p.loc[p.Player=='Priyansh Arya','Runs'].iloc[0]==475
    assert p.loc[p.Player=='Prabhsimran Singh','Runs'].iloc[0]==549
    assert conventional_aggregate(m.iloc[:0],a.iloc[:0],d).empty
    for kind in (False,True):
        t=conventional_aggregate(m,a,d,kind)
        assert t['Total Impact'].isna().all()
    print('All checks passed.')
if __name__=='__main__':test()
