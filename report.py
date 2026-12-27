from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.utils import simpleSplit
import csv
c=Canvas('Night-Owl.pdf',pagesize=(612,792))
c.setTitle('Zippto Night Owl | Decision and evidence')
ink='#142F46';green='#00766E';red='#B54125'
def line(t,size=11,font='Helvetica',color=ink,step=16):
 global y
 for part in simpleSplit(t,font,size,524):
  c.setFillColor(color);c.setFont(font,size);c.drawString(44,y,part);y-=step
 assert y>24,y
def head(t):
 global y
 y-=10;line(t,14,'Helvetica-Bold',green,22)
def page(t):
 global y
 if c.getPageNumber()>1 or 'y' in globals():c.showPage()
 y=747;line('ZIPPTO    /    NIGHT OWL                                         FINANCE & GROWTH     /     %02d'%c.getPageNumber(),10,'Helvetica-Bold',green,37)
 line(t,23,'Helvetica-Bold',ink,36)
 c.setFont('Helvetica',9);c.drawString(44,23,'Zippto v1.1    /    28 Sep - 22 Nov 2026    /    IST    /    INR unless indicated')
def rows(name):return list(csv.DictReader(open(name+'.csv')))
page('CFO memo  /  End the blanket fee waiver')
line('Keep a paid pilot in Bengaluru. Test fewer overlapping stores in Mumbai and pause weak shifts in Gurugram and Hyderabad where the cost can be avoided.',14,'Helvetica-Bold',ink,20)
head('1    Night deliveries lost INR 631,513 in eight weeks')
line('Across 29,343 orders, each delivery generated 48.71 after goods margin, fees, riders and packaging. Store coverage cost 70.23 per order. The result was a loss of 21.52 per delivery, compared with a gain of 97.17 by day.')
head('2    Order density determines which shifts can survive')
line('Each enabled store needs about 48 orders per night at the observed contribution before store costs. Actual volume averaged 32.7. Bengaluru came closest to break-even at -1.77 per order. Hyderabad lost 52.14 and Gurugram lost 50.65.')
head('3    The waiver bought volume at a loss')
line('Free delivery raised orders per assigned user by 14.85%. But it cut contribution before store costs by 12.48 per user, even after counting the extra orders. The weekly order advantage fell from 0.029 per user to roughly zero.')
head('What could change the decision')
line('Repeat is high at 85.72%, yet eight weeks cannot establish lasting habit. Closing a shift may lose customers or overload nearby stores. If staffing is already committed, positive contribution before store cost supports operating through the commitment.')
head('Next four weeks')
line('Randomize paid coverage by store cluster and weekday. Compare total contribution across night and day, including costs actually avoided. Track refunds and on-time delivery. Expand only where contribution stays positive without harming service.')
page('From raw records to delivered orders')
head('One order ID, one delivery')
for t in ['340,249  raw rows across 3 August to 22 November','336,547  unique IDs after removing 3,702 repeats','335,647  after excluding 900 tests (870 delivered and 30 cancelled)','326,986  after excluding 8,661 remaining cancellations','316,981  deliveries after separating 10,005 negative refund records','173,726  post-launch deliveries, including 29,343 at night']:
 line(t,11,'Helvetica-Bold',ink,21)
head('Normalize before assigning dates')
line('102,224 raw timestamps ended in Z. Add 330 minutes to these UTC values and leave local timestamps unchanged. Classify on placement in IST, from 00:00 inclusive to 04:00 exclusive. Launch starts at local midnight on 28 September.')
line('Use store master city for all rows. This corrected 102,359 raw labels across 13 spellings to four cities. Neither operation removes rows. No repeated ID had conflicting normalized time or store city.')
head('Keep refunds tied to the original basket')
line('Strip the -R suffix and join the absolute negative amount to the delivered ID. All 10,005 matched. Use the original order time for net GMV and refund rates. Revenue follows the cost sheet exactly. A sensitivity subtracting 22% of refunded GMV lowers night margin by another 2.84 per order.')
head('AI judgment and checks')
line('AI generated the cleaning pipeline, queries, statistical analysis, dashboard and narrative. An initial exact-row duplicate check found only 1,133 repeats. Comparing by ID exposed 2,569 more with alternate city labels or timestamp formats. Normalizing both fields resolved the differences. Additional checks reconciled fixed spend and tested fee assignment against actual payments.')
page('Contribution per delivery')
line('Revenue = 22% of (GMV less discount) plus delivery fee. Deduct hourly rider cost, 7 for packaging and the allocated night shift. Day carries no night charge.')
head('Average order economics')
def mono(t,color=ink):line(t,9,'Courier',color,15)
mono('Segment           N     GMV   Disc    Fee    Rev  Rider  Store      CM',green)
def row(label,r):
 mono(f"{label:13}{int(r['orders']):6}"+''.join(f'{float(r[k]):7.2f}' for k in ['gmv','discount','delivery_fee','rev','rider','fixed','cm']),red if float(r['cm'])<0 else ink)
for r in rows('band'):row(r['band'],r)
head('City and four-hour block  /  start hour in IST')
mono('City / hour       N     GMV   Disc    Fee    Rev  Rider  Store      CM',green)
for r in rows('city_hour_block'):row(r['city'][:9]+' '+r['hour_block'].zfill(2),r)
head('Store ledger')
line('16 enabled stores x 56 nights x 2,300 = 2,060,800. Divide each shift charge across its deliveries. All 896 shifts had orders. The pipeline also reserves empty shifts for allocation within their city and week.',10)
page('The fee experiment')
line('All 42,000 users were assigned on launch day. Control had 20,902 users and free delivery had 21,098 (50:50 split test p = .339). City free shares ranged from 49.5% to 50.5%. All 13,589 control night orders paid 25 and all 15,754 treatment orders paid zero.')
head('Free minus control  /  95% confidence intervals')
mono('Measure           Control      Free     Change       Low      High        p',green)
for i,r in enumerate(rows('experiment')):
 if i==9:head('Weekly night orders per assigned user')
 p=float(r['p'])
 mono(f"{r['Measure']:16}"+''.join(f'{float(r[k]):10.4f}' for k in ['Control','Free','Delta','Low','High'])+('    <.001' if p<.001 else f'{p:9.3f}'))
head('What the comparison supports')
line('Conversion is the percentage with a night delivery. Its change is in percentage points. Buyers ordered more often, but buyer composition can change. The primary comparison includes zero-order users. AOV and conversion show no clear change.',10)
line('Late minus early compares weeks 5-8 with 1-4 within user. The decline supports a fading effect. Weekly tests are exploratory. Other time-varying factors may contribute.',10)
line('Two-sided normal tests use independent user-level variances. Ratio estimates use the delta method on user totals. Shared store costs make allocated CM sensitive to volume. Variable contribution per user holds coverage fixed and better measures the fee decision.',10)
page('Demand after launch')
head('Did night buyers also order more by day?')
line('The 8,968 night buyers averaged 3.439 day orders over eight weeks. Other assigned users averaged 3.437. Before launch those groups averaged 3.454 and 3.399 orders. The comparison is descriptive because customers chose whether to order at night.')
line('Random assignment gives a separate check. Free delivery changed daytime orders by +0.033 per user (95% interval -0.026 to +0.091). There is little evidence of a daytime benefit or displacement.')
head('Four-week baseline  /  unchanged operating policy')
for i,v in enumerate([3946,3766,3791,3560,3538,3637,3567,3538]):
 c.setFillColor(green);c.rect(115,y-2,v/11,11,fill=1,stroke=0);mono(f'Week {i+1}'+ ' '*78+str(v))
head('23 Nov - 20 Dec 2026   /   14,280 projected orders')
line('Use the final four weeks to reduce the influence of launch promotions. The mean is 3,570 orders for each week starting 23 Nov, 30 Nov, 7 Dec and 14 Dec. At observed economics this implies roughly INR 307,000 in further losses.')
line('This is a planning baseline. Eight observations cannot establish seasonality. The final four weeks ranged from 3,538 to 3,637 orders. That range is historical, not a prediction interval. Reforecast after fee or coverage changes.')
for start in [0,6]:
 page('Answer table  /  %02d to %02d'%(start+1,start+6))
 line('SQLite queries run against the tables built by build.py. Orders contains post-launch deliveries. Audit preserves raw counts and the full-period delivery count.',10)
 for r,title in zip(rows('answers')[start:start+6],['Delivered, all weeks','Net GMV by city, descending','Night share (%)','Average basket','On time (%)','Contribution per order','Lowest night margin per order','Repeat among night buyers (%)','Refunded GMV (%)','Duplicates removed','Raw UTC rows','Orders per assigned user: control, free, lift (%)'][start:]):
  head(r['Q']+'   '+title);line(r['Answer'],11,'Helvetica-Bold');line(r['SQLite'],9,'Courier',ink,12);y-=9
c.save()
