import streamlit as st
import pandas as pd
st.set_page_config(page_title='Zippto | Night Owl', layout='wide')
@st.cache_data
def data():return pd.read_csv('dashboard.csv.gz')
d=data()
st.title('Night Owl  /  Delivery economics')
st.caption('28 Sep – 22 Nov 2026  ·  IST  ·  Delivered orders  ·  INR')
for key,title in [('city','City'),('band','Hour band'),('week','Launch week'),('grp','Experiment group'),('hour','Hour starting'),('store_id','Store')]:
 opts=sorted(d[key].unique())
 pick=st.sidebar.multiselect(title,opts,default=['Night'] if key=='band' else [])
 if pick:d=d[d[key].isin(pick)]
st.sidebar.caption('Clear a filter to include all values. Night runs from midnight to 04:00, exclusive.')
if d.empty:
 st.info('No matching deliveries. Clear a filter.');st.stop()
def metrics(x):
 return pd.Series({'Orders':len(x),'GMV':x.gmv.sum(),'AOV':x.gmv.mean(),'CM/order':x.cm.mean(),'Repeat %':100*x.buyer.value_counts().ge(2).mean(),'On time %':100*x.ontime.mean()})
m=metrics(d)
for col,(key,val) in zip(st.columns(6),m.items()):
 col.metric(key,f'{val:,.0f}' if key in ['Orders','GMV'] else f'{val:,.2f}')
st.caption('Repeat counts buyers with 2+ deliveries within the selection. Store cost stays allocated across all orders on each store-night.')
a,b=st.columns(2)
a.subheader('Weekly orders')
a.bar_chart(d.groupby('week').size().rename('Orders'),color='#087F78')
b.subheader('Contribution per order by city')
b.bar_chart(d.groupby('city').cm.mean(),color='#D46B43')
st.subheader('Explore the breakdown')
keys=st.multiselect('Group by',['city','week','band','hour','grp','store_id'],['city','store_id'])
if keys:
 table=d.groupby(keys).apply(metrics).reset_index().round(2)
 st.dataframe(table,hide_index=True)
 st.download_button('Download breakdown',table.to_csv(index=False),'breakdown.csv')
st.subheader('Ask the data')
st.caption('Keyword lookup within the current filters. Try “worst city”, “best store”, “repeat” or “margin”.')
for q in st.session_state.get('history',[]):
 st.chat_message('user').write(q[0]);st.chat_message('assistant').write(q[1])
if q:=st.chat_input('Ask about these deliveries'):
 t=q.lower()
 if 'city' in t or 'store' in t:
  v=d.groupby('store_id' if 'store' in t else 'city').cm.mean()
  k=v.idxmax() if 'best' in t else v.idxmin()
  ans=f'{k} has the {"highest" if "best" in t else "lowest"} contribution at INR {v[k]:,.2f} per order.'
 else:
  ans=next((f'{k} = {m[k]:,.2f}' for word,k in [('margin','CM/order'),('repeat','Repeat %'),('time','On time %'),('aov','AOV'),('gmv','GMV'),('orders','Orders')] if word in t),'Try orders, AOV, GMV, margin, repeat or on time.')
 st.session_state.setdefault('history',[]).append((q,ans))
 st.rerun()
