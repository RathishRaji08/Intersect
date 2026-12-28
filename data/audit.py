"""Audit the four CSVs. Run in the folder that holds them: python audit.py  (needs pandas)"""
import pandas as pd, numpy as np, re
L=lambda f:pd.read_csv(f,dtype=str,keep_default_na=False)
b,o,v,m=map(L,['bdms.csv','outlets.csv','visit-log.csv','billing-monthly.csv'])
out=[]
def P(*a): out.append(' '.join(str(x) for x in a))
def H(t): P('\n## '+t)
H('Sizes'); P('bdms',len(b),'| outlets',len(o),'| visits',len(v),'| billing rows',len(m))
H('Outlet codes')
codes=set(o['Outlet Code'])
P('duplicate codes in master:',o['Outlet Code'].duplicated().sum())
P('visit codes not in master:',sorted(set(v['Outlet Code'])-codes))
P('billing codes not in master:',sorted(set(m['Outlet Code'])-codes))
H('Towns')
alias={'madras':'chennai','cbe':'coimbatore','mdu':'madurai','trichy':'trichy','tiruchirappalli':'trichy','tiruppur':'tirupur','nellai':'tirunelveli','tanjore':'thanjavur'}
norm=lambda t:alias.get(t.strip().lower(),t.strip().lower())
o['town']=o.Town.map(norm); b['town']=b.Territory.map(norm)
P('raw spellings:',o.Town.nunique(),'-> normalised:',o.town.nunique()); P(o.town.value_counts().to_dict())
H('Names')
n=o['Outlet Name'].str.strip().str.lower(); k=o[n!=''].assign(n=n).groupby(['n','town']).size()
P('blank names:',(n=='').sum(),'| same name in same town: groups',(k>1).sum(),'outlets',k[k>1].sum())
H('Status / credit days / type')
P(o.Status.str.lower().value_counts().to_dict()); P(o['Credit Days'].value_counts().to_dict()); P(o.Type.value_counts().to_dict())
H('Phones')
def ph(x):
    d=re.sub(r'\D','',x)
    if len(d)==12 and d.startswith('91'): d=d[2:]
    return d
p=o.Phone.map(ph); P('blank',(o.Phone=='').sum(),'| not blank but not 10 digits',((o.Phone!='')&(p.str.len()!=10)).sum(),'| shared by 2+ outlets',p[p.str.len()==10].duplicated(keep=False).sum())
H('Date formats')
shape=lambda s:re.sub(r'[A-Za-z]{3}','Mon',re.sub(r'\d','9',s))
P('onboarded:',o.Onboarded.map(shape).value_counts().to_dict()); P('visit date:',v['Visit Date'].map(shape).value_counts().to_dict())
def date(s):
    for f in ('%Y-%m-%d','%d/%m/%Y','%d-%b-%y','%d-%m-%Y'):
        try: return pd.to_datetime(s,format=f)
        except ValueError: pass
    return pd.NaT
v['d']=v['Visit Date'].map(date); P('unparsed visit dates:',v.d.isna().sum(),'| range',v.d.min().date(),'to',v.d.max().date(),'| Sunday visits',(v.d.dt.dayofweek==6).sum())
H('Coordinates')
has=o[o.Latitude!=''].copy(); P('missing:',len(o)-len(has))
has['lat']=has.Latitude.astype(float); has['lon']=has.Longitude.astype(float)
P('outside Tamil Nadu box:',((~has.lat.between(8,13.6))|(~has.lon.between(76.2,80.4))).sum())
a=np.radians(has[['lat','lon']].values); close=set(); pairs=0
for i in range(len(a)):
    d=6371000*np.hypot(a[i+1:,0]-a[i,0],(a[i+1:,1]-a[i,1])*np.cos(a[i,0]))
    for j in np.where(d<30)[0]: pairs+=1; close|={has.iloc[i]['Outlet Code'],has.iloc[i+1+j]['Outlet Code']}
P('pairs within 30 m:',pairs,'| outlets involved',len(close))
P(o[o['Outlet Code'].isin(close)].groupby('town').size().to_dict())
H('Visit log')
P('blank outlet name',(v['Outlet Name']=='').sum(),'| blank check-in',(v['Check In']=='').sum(),'| blank duration',(v['Duration (mins)']=='').sum(),'| blank purpose',(v.Purpose=='').sum(),'| blank remarks',(v.Remarks=='').sum())
h=pd.to_numeric(v['Check In'].str.split(':').str[0],errors='coerce'); P('check-in before 8am or after 9pm:',((h<8)|(h>=21)).sum(), v[(h<8)|(h>=21)]['Check In'].head(8).tolist())
P('check-in text shapes:',v['Check In'].map(shape).value_counts().to_dict())
x=v.merge(o[['Outlet Code','Outlet Name','town']],on='Outlet Code',suffixes=('','_m')).merge(b[['BDM Code','town','Name']],on='BDM Code',suffixes=('','_b'))
P('logged name differs from master:',((x['Outlet Name'].str.strip()!='')&(x['Outlet Name'].str.strip().str.lower()!=x['Outlet Name_m'].str.strip().str.lower())).sum())
P('BDM name does not match code:',(x['BDM Name']!=x.Name).sum())
P('visits outside BDM territory:',(x.town!=x.town_b).sum())
P('same BDM+outlet+day repeated rows:',v.duplicated(['BDM Code','Outlet Code','d']).sum())
P('same BDM+day+minute at different outlets:',v[v['Check In']!=''].duplicated(['BDM Code','d','Check In'],keep=False).sum())
dur=pd.to_numeric(v['Duration (mins)'],errors='coerce'); P('duration <=5 min:',(dur<=5).sum(),'of',dur.notna().sum())
P('remarks say shop closed/owner away but duration >=20:',(v.Remarks.str.lower().isin(['shop closed','owner not available'])&(dur>=20)).sum())
pd_=v.groupby(['BDM Code','d']).size(); P('visits per BDM per day: median',pd_.median(),'max',pd_.max())
H('Billing')
m['U']=pd.to_numeric(m.Units,errors='coerce'); m['V']=pd.to_numeric(m.Value,errors='coerce')
P('months:',sorted(m.Month.unique()),'| duplicate outlet-month rows',m.duplicated(['Outlet Code','Month']).sum())
P('zero-unit rows',(m.U==0).sum(),'| negative',(m.U<0).sum(),'| blank',m.U.isna().sum())
t=m[m.U>0].pivot_table(index='Outlet Code',columns='Month',values='U',aggfunc='sum').reindex(o['Outlet Code']).fillna(0)
months=sorted(m.Month.unique()); last=months[-1]
P('billing outlets per month:',(t>0).sum().to_dict())
ever=(t.sum(axis=1)>0); quiet=ever&(t[months[-2:]].sum(axis=1)==0)
P('never billed in 6 months:',(~ever).sum(),'| billed earlier but none in last 2 months:',quiet.sum(),'| billed last month:',(t[last]>0).sum(),'| down vs previous month:',(t[last]<t[months[-2]]).sum())
H('Effort vs value')
vc=v['Outlet Code'].value_counts().reindex(o['Outlet Code']).fillna(0).values
g=np.where(t[last]>0,'billed last month',np.where(quiet,'gone quiet',np.where(ever,'billed prior month only','never billed')))
P(pd.DataFrame({'g':g,'visits':vc}).groupby('g').visits.agg(['count','sum','mean']).round(1).to_string())
open('audit.md','w').write('# Data audit\n'+'\n'.join(out)+'\n')
print('\n'.join(out))
