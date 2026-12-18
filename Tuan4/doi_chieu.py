"""Tính độc lập từ 10 CSV để đối chiếu với Pig."""
import pandas as pd
from pathlib import Path
root = Path(__file__).resolve().parent
parts = [[], [], [], []]
for y in range(1987, 1997):
    print(y, flush=True)
    for d in pd.read_csv(root.parent/'Tuan3'/'dataexpo'/f'{y}.csv',
            usecols=[1,8,14,15,16,21], chunksize=400000, keep_default_na=False,
            na_values={'ArrDelay':['NA',''], 'DepDelay':['NA','']}):
        a = d.ArrDelay.fillna(0).clip(lower=0).astype('int64')
        b = d.DepDelay.fillna(0).clip(lower=0).astype('int64')
        late = (a+b)>0
        ok = d.Cancelled.eq(0)
        parts[0].append(pd.DataFrame({'arr':a,'dep':b,'total':a+b})[late].groupby(d.Month).sum())
        parts[1].append(d[ok].groupby('UniqueCarrier').ArrDelay.agg(['size','sum','count']))
        parts[2].append(b.groupby(d.Origin).agg(['size','sum']))
        parts[3].append(late[ok].groupby(d.Month).agg(['size','sum']))
m,c,o,r = [pd.concat(p).groupby(level=0).sum() for p in parts]
c['avg'] = c['sum']/c['count']
c = c.dropna().sort_values('avg',kind='stable').head(5)[['size','avg']]
o = o.sort_values('sum',ascending=False,kind='stable').head(10)
r['rate'] = 100*r['sum']/r['size']
for name,t in zip(['month_delay','top5_carrier','top10_origin','month_rate'],[m,c,o,r]):
    dest = root/'doi_chieu'/('out_'+name)
    dest.mkdir(exist_ok=True,parents=True)
    t.to_csv(dest/'part-00000',sep='\t',header=False)
    print(t)
