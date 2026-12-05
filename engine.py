"""Forecast occupied rooms and optimize simulated daily room revenue."""
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor

COLS=['date','rooms_available','rooms_sold','room_rate','competitor_rate','event']
FEATURES=['weekday','sin_year','cos_year','event','relative_competitor','relative_rate']

def sample_data():
    rng=np.random.default_rng(42)
    date=pd.date_range('2024-01-01',periods=1071)
    weekday=date.dayofweek.to_numpy(); season=np.cos(2*np.pi*(date.dayofyear.to_numpy()-20)/365.25)
    event=(rng.random(len(date))<.09).astype(int)
    comp=np.round(4000+650*season+400*(weekday>=4)+500*event+rng.normal(0,100,len(date)))
    rate=np.full(len(date),4000)
    sold=np.clip(np.round(53+15*season+13*(weekday>=4)+20*event+0.006*(comp-4000)+rng.normal(0,5,len(date))),0,100).astype(int)
    return pd.DataFrame(dict(date=date,rooms_available=100,rooms_sold=sold,room_rate=rate,competitor_rate=comp,event=event))

def validate(df):
    if not set(COLS).issubset(df.columns): raise ValueError('Required columns: '+', '.join(COLS))
    df=df[COLS].copy(); df['date']=pd.to_datetime(df.date,errors='raise',format='%Y-%m-%d')
    if df.date.isna().any(): raise ValueError('Dates cannot be blank')
    for c in COLS[1:]: df[c]=pd.to_numeric(df[c],errors='raise')
    if not np.isfinite(df[COLS[1:]].to_numpy()).all(): raise ValueError('Numbers must be finite')
    df=df.sort_values('date').reset_index(drop=True)
    if len(df)<90 or len(df)>10000: raise ValueError('Supply 90–10,000 daily rows')
    if df.date.duplicated().any() or not (df.date.diff().dropna()==pd.Timedelta(days=1)).all(): raise ValueError('Dates must be unique and consecutive')
    if (df.rooms_available<=0).any() or (df.rooms_sold<0).any() or (df.rooms_sold>df.rooms_available).any(): raise ValueError('Invalid room inventory')
    for c in ['rooms_available','rooms_sold']:
        if (df[c]%1!=0).any(): raise ValueError('Room counts must be integers')
    if (df[['room_rate','competitor_rate']]<=0).any().any(): raise ValueError('Rates must be positive')
    if not df.event.isin([0,1]).all(): raise ValueError('Event must be 0 or 1')
    return df

def features(df,ref):
    day=df.date.dt.dayofyear
    return pd.DataFrame(dict(weekday=df.date.dt.dayofweek,sin_year=np.sin(2*np.pi*day/365.25),cos_year=np.cos(2*np.pi*day/365.25),event=df.event,relative_competitor=df.competitor_rate/ref,relative_rate=df.room_rate/ref))[FEATURES]

def forest(): return RandomForestRegressor(n_estimators=100,max_depth=8,min_samples_leaf=4,random_state=42,n_jobs=1)

def optimize(q,cap,base,sensitivity,low,high):
    # Include the static price in the search; revenue cannot be worse under the same model.
    candidates=np.unique(np.r_[np.linspace(low,high,121),base])
    demand=np.clip(q-cap*sensitivity*(candidates/base-1),0,cap)
    revenue=candidates*demand
    i=int(np.argmax(revenue))
    return float(candidates[i]),float(demand[i]),float(revenue[i])

def run(df,settings=None):
    df=validate(df); s=settings or {}
    def num(key,default):
        value=float(s.get(key,default))
        if not np.isfinite(value): raise ValueError('Invalid '+key)
        return value
    base=num('base',df.room_rate.tail(30).median()); cap=num('capacity',df.rooms_available.iloc[-1]); comp=num('competitor',df.competitor_rate.tail(30).median()); e=num('sensitivity',.65)
    low=num('min_rate',base*.7); high=num('max_rate',base*1.3)
    if not (0<low<=base<=high<=1e7 and 0<cap<=1e6 and cap%1==0 and 0<comp<=1e7 and .1<=e<=2): raise ValueError('Check price bounds, capacity, competitor rate and sensitivity (0.1–2)')
    start=df.date.iloc[-1]+pd.Timedelta(days=1); dates=pd.date_range(start,periods=30)
    events=set(str(s.get('events','')).replace(' ','').split(','))-{''}
    if not events.issubset(set(dates.strftime('%Y-%m-%d'))): raise ValueError('Event dates must be within the 30-day forecast (YYYY-MM-DD, comma separated)')
    # Holdout evaluation uses only features known for each held-out day; reported as conditional backtest.
    train,test=df.iloc[:-30],df.iloc[-30:]; ref=float(train.room_rate.median())
    model=forest().fit(features(train,ref),train.rooms_sold/train.rooms_available)
    pred=np.clip(model.predict(features(test,ref)),0,1)*test.rooms_available.to_numpy()
    weekdays=(train.rooms_sold/train.rooms_available).groupby(train.date.dt.dayofweek).mean()
    naive=test.date.dt.dayofweek.map(weekdays).to_numpy()*test.rooms_available.to_numpy()
    actual=test.rooms_sold.to_numpy(); mae=float(np.abs(pred-actual).mean()); naive_mae=float(np.abs(naive-actual).mean())
    ref=float(df.room_rate.median()); model=forest().fit(features(df,ref),df.rooms_sold/df.rooms_available)
    future=pd.DataFrame(dict(date=dates,room_rate=base,competitor_rate=comp,event=[int(d in events) for d in dates.strftime('%Y-%m-%d')]))
    X=features(future,ref); forecast=np.clip(model.predict(X),0,1)*cap
    no_event=future.copy(); no_event['event']=0
    without=model.predict(features(no_event,ref))*cap
    rows=[]
    for i,day in enumerate(dates):
        q=float(forecast[i]); p,sold,rev=optimize(q,cap,base,e,low,high)
        # Comparison is within the assumed demand curve, not causal evidence.
        direction='Raise rate' if p>base+1e-6 else 'Lower rate' if p<base-1e-6 else 'Keep rate'
        reasons=[f'{q/cap:.0%} forecast occupancy at reference rate',day.day_name(),f'Competitor input ₹{comp:,.0f}']
        if future.event.iloc[i]: reasons.append(f'Event scenario: model changes forecast by {q-without[i]:+.1f} rooms')
        if q>=cap*.98: reasons.append('Near capacity; latent demand unknown')
        reasons.append(f'{direction}: best modeled revenue within bounds at sensitivity {e:g}')
        rows.append(dict(date=day.strftime('%Y-%m-%d'),forecast=q,rooms=sold,rate=p,static_revenue=base*q,revenue=rev,available=cap-sold,reason=' · '.join(reasons),event=bool(future.event.iloc[i])))
    static=sum(r['static_revenue'] for r in rows); total=sum(r['revenue'] for r in rows); sold=sum(r['rooms'] for r in rows); n=30*cap
    return dict(rows=rows,settings=dict(base=base,capacity=cap,competitor=comp,sensitivity=e,min_rate=low,max_rate=high,events=','.join(sorted(events))),metrics=dict(revenue=total,static_revenue=static,uplift=(total/static-1)*100 if static else None,occupancy=sold/n*100,static_occupancy=sum(forecast)/n*100,revpar=total/n,static_revpar=static/n,adr=total/sold if sold else 0,mae=mae,baseline_mae=naive_mae,history_days=len(df),holdout_start=test.date.iloc[0].strftime('%Y-%m-%d')),importance={k:float(v) for k,v in zip(FEATURES,model.feature_importances_)},holdout=[dict(date=d.strftime('%Y-%m-%d'),actual=float(a),predicted=float(p),baseline=float(b)) for d,a,p,b in zip(test.date,actual,pred,naive)])

if __name__=='__main__':
    sample_data().to_csv('data/demo_history.csv',index=False,date_format='%Y-%m-%d')
