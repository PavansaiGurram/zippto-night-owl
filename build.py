import pandas as pd,numpy as np,sqlite3,sys,math,json
from pathlib import Path
root=Path(sys.argv[1])
def read(name):return pd.read_csv(root/(name+'.csv'))
r=read('orders')
s=read('stores').set_index('store_id')
u=read('experiment_assignment').merge(read('customers'),validate='1:1').set_index('customer_id')
cost=json.loads((root/'cost_sheet.json').read_text())
utc=r.created_at.str.endswith('Z')
r['t']=pd.to_datetime(r.created_at.str.rstrip('Z'),format='mixed')+pd.to_timedelta(utc.astype(int)*330,unit='m')
print('raw utc city',utc.sum(),(r.city!=r.store_id.map(s.city)).sum())
r.city=r.store_id.map(s.city)
print('conflicts',len(r.drop_duplicates(['order_id','t','city']))-r.order_id.nunique())
d=r.drop_duplicates('order_id')
f=d[d.status=='REFUNDED'].copy()
f.index=f.order_id.str.removesuffix('-R')
a=d[(~d.is_test)&(d.status=='DELIVERED')].copy()
print('unmatched',(~f.index.isin(a.order_id)).sum(),a.t.min(),a.t.max(),u.shape,u.assigned_at.value_counts())
a['refund']=-a.order_id.map(f.gmv).fillna(0)
a['grp']=a.customer_id.map(u.experiment_group)
a['hour']=a.t.dt.hour
a['band']=np.where(a.hour<4,'Night','Day')
a['week']=(a.t-pd.Timestamp('2026-09-28')).dt.days//7+1
a['date']=a.t.dt.date
a['ontime']=(a.delivered_minutes<=a.promised_minutes).astype(int)
a['rider']=a.hour.map(read('cost_rider_by_hour').set_index('hour').rider_cost_per_order)
a['rev']=(a.gmv-a.discount)*cost['gross_margin_on_goods']+a.delivery_fee
a['variable']=a.rev-a.rider-cost['packaging_cost_per_order']
b=a[a.week>0].copy()
assert not b[['grp','rider','city','delivered_minutes']].isna().any().any()
n=b[b.hour<4]
assert n.store_id.map(s.night_enabled).all()
grid=pd.MultiIndex.from_product([s[s.night_enabled].index,pd.date_range('2026-09-28',periods=56).date],names=['store_id','date'])
counts=n.groupby(['store_id','date']).size().reindex(grid,fill_value=0)
K=cost['night_store_cost_per_store_per_night_inr']
b['fixed']=0.
b.loc[n.index,'fixed']=K/n.groupby(['store_id','date']).hour.transform('size')
empty=counts[counts==0].reset_index()
empty['city']=empty.store_id.map(s.city)
empty['week']=(pd.to_datetime(empty.date)-pd.Timestamp('2026-09-28')).dt.days//7+1
print('empty',empty.groupby('city').size())
for (city,w),g in empty.groupby(['city','week']):
 mask=(b.city==city)&(b.week==w)&(b.hour<4)
 b.loc[mask,'fixed']+=K*len(g)/mask.sum()
assert np.isclose(b.fixed.sum(),K*len(grid))
b['cm']=b.variable-b.fixed
db=sqlite3.connect(':memory:')
pd.DataFrame({'raw':[len(r)],'duplicates':[len(r)-len(d)],'utc':[utc.sum()],'delivered':[len(a)]}).to_sql('audit',db,index=False)
u.reset_index().rename(columns={'experiment_group':'grp'}).to_sql('users',db,index=False)
b.drop(columns=['t','date']).to_sql('orders',db,index=False)
queries="""select delivered from audit
select city,round(sum(gmv-refund),2) net from orders group by city order by net desc
select round(100*avg(band='Night'),3) pct from orders
select band,round(avg(gmv),2) aov from orders group by band
select band,round(100*avg(ontime),2) pct from orders group by band
select band,round(avg(cm),2) margin from orders group by band
select city,round(avg(cm),2) margin from orders where band='Night' group by city order by avg(cm) limit 1
select round(100*avg(k>=2),2) pct from (select count(*) k from orders where band='Night' group by customer_id)
select band,round(100*sum(refund)/sum(gmv),3) pct from orders group by band
select duplicates from audit
select utc from audit
with x as (select users.grp,1.0*count(order_id)/count(distinct users.customer_id) m from users left join orders using(customer_id) where_condition group by users.grp) select round(min(case when grp='control' then m end),5) control,round(max(case when grp='free_delivery' then m end),5) free,round(100*(sum(case when grp='free_delivery' then m else -m end)/sum(case when grp='control' then m else 0 end)),2) lift from x""".replace('orders using(customer_id) where_condition',"(select * from orders where band='Night') using(customer_id)")
ans=[]
for i,q in enumerate(queries.splitlines(),1):
 z=pd.read_sql(q,db)
 ans.append([i,' / '.join(' '.join(map(str,row)) for row in z.values.tolist()),q])
print(ans and [x[1] for x in ans])
pd.DataFrame(ans,columns=['Q','Answer','SQLite']).to_csv('answers.csv',index=False)
b['hour_block']=b.hour//4*4
cols=['gmv','discount','delivery_fee','rev','rider','fixed','cm','refund']
for keys in [['band'],['city','band'],['city','hour_block']]:
 t=b.groupby(keys)[cols].mean()
 t.insert(0,'orders',b.groupby(keys).size())
 print(t.round(2))
 t.to_csv('_'.join(keys)+'.csv')
b['buyer']=pd.factorize(b.customer_id)[0]
b[['city','week','band','hour','grp','buyer','gmv','cm','ontime','store_id']].to_csv('dashboard.csv.gz',index=False)
n=b[b.hour<4]
g=u.experiment_group.eq('free_delivery')
print(pd.crosstab(u.city,g),g.sum(),math.erfc(abs(g.sum()-21000)/math.sqrt(21000)))
def per(df,col=None):
 h=df.groupby('customer_id')
 return (h[col].sum() if col else h.size()).reindex(u.index,fill_value=0)
rows=[]
def test(name,y,x=None):
 if x is None:x=y*0+1
 def arm(m):
  v=y[m].sum()/x[m].sum()
  return v,((y[m]-v*x[m])/x[m].mean()).var()/m.sum()
 c,v=arm(~g);t,w=arm(g)
 e=t-c;se=math.sqrt(v+w)
 rows.append([name,c,t,e,e-1.96*se,e+1.96*se,math.erfc(abs(e)/se/2**.5)])
k=per(n)
test('Pre orders',per(a[a.week<=0]))
test('Conversion pp',100*(k>0))
test('Orders/user',k)
test('Orders/buyer',k,k.gt(0).astype(int))
test('AOV',per(n,'gmv'),k)
test('CM/order',per(n,'cm'),k)
test('CM/user',per(n,'cm'))
test('Variable/user',per(n,'variable'))
test('Day orders',per(b[b.hour>=4]))
for w in range(1,9):test('Week '+str(w),per(n[n.week==w]))
test('Late - early', (per(n[n.week>4])-per(n[n.week<=4]))/4)
out=pd.DataFrame(rows,columns=['Measure','Control','Free','Delta','Low','High','p'])
print(out.round(5).to_string(index=False))
out.to_csv('experiment.csv',index=False)
print('fees',pd.crosstab(n.grp,n.delivery_fee))
print('day pre post',pd.concat([per(a[a.week<=0]),per(b[b.hour>=4])],axis=1).groupby(k>0).mean())
print(n.cm.sum(),n.variable.mean(),n.groupby('week').size(),k.gt(0).sum())
