import csv, random, math, statistics as st
from collections import Counter, defaultdict
from datetime import datetime,timedelta
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch,FancyArrowPatch
root=Path(__file__).resolve().parent
rng=random.Random(20270101)
start=datetime(2026,1,1); cutoff=datetime(2027,1,1)
params={
 'Employee records':(1500,7,9,0.18,18,0.08,24),
 'Policy and benefits':(1350,10,15,0.25,24,0.12,30),
 'Workforce changes':(750,18,30,0.42,48,0.72,72),
}
targets={'P1':(4,24),'P2':(12,72),'P3':(24,120)}
def dur(mean):return max(.1,rng.gammavariate(2,mean/2))
def stamp(h):return (start+timedelta(hours=h)).isoformat(timespec='minutes')
end=(cutoff-start).total_seconds()/3600
rows=[]
for cat,(n,q,w,pr,wr,pa,ap) in params.items():
 for j in range(n):
  arrival=rng.uniform(0,end-0.01)
  pri=rng.choices(['P1','P2','P3'],[.1,.38,.52])[0]
  factor={'P1':.55,'P2':.9,'P3':1.2}[pri]
  queue=dur(q)*factor
  touch=dur(w)*factor
  wait=dur(wr) if rng.random()<pr else 0.0
  approve=dur(ap) if rng.random()<pa else 0.0
  # Phases: queue, analyst review, clarification, final analyst review, approver.
  picked=arrival+queue
  ask=picked+touch*.6
  reply=ask+wait
  reviewed=reply+touch*.4
  close=reviewed+approve
  status='Queued' if end<picked else 'In review' if end<ask or reply<=end<reviewed else 'Waiting for requester' if ask<=end<reply else 'Awaiting approval' if reviewed<=end<close else 'Resolved'
  ptarget,rtarget=targets[pri]
  age=end-arrival
  observed_pause=max(0,min(end,reply)-ask) if end>ask else 0
  pickup_eligible= picked<=end or age>=ptarget
  pickup_met= pickup_eligible and queue<=ptarget and picked<=end
  resolved=close<=end
  net=(close-picked-wait) if resolved else (max(0,end-picked)-observed_pause if picked<=end else 0)
  rows.append(dict(category=cat,priority=pri,arrival=arrival,picked=picked,close=close,status=status,queue=queue,touch=touch,requester_wait=wait,approval_wait=approve,observed_requester_wait=observed_pause,pickup_target=ptarget,resolution_target=rtarget,pickup_eligible=pickup_eligible,pickup_met=pickup_met,resolution_met=resolved and net<=rtarget,net=net,overdue=(not resolved) and ((end-arrival>ptarget) if status=='Queued' else net>rtarget)))
rows.sort(key=lambda r:r['arrival'])
for i,r in enumerate(rows,1):r['ticket_id']=f'DEMO-{i:04d}'
closed=[r for r in rows if r['status']=='Resolved']; opened=[r for r in rows if r['status']!='Resolved']
eligible=[r for r in rows if r['pickup_eligible']]
pct=lambda a,b:100*a/b if b else 0
monthly=Counter((start+timedelta(hours=r['arrival'])).strftime('%b') for r in rows)
# Do not expose future simulated timestamps or future wait durations in the snapshot CSV.
fields=['ticket_id','category','priority','submitted_at','picked_up_at','resolved_at','status_at_snapshot','pickup_target_hours','resolution_target_net_hours','pickup_eligible','pickup_met','resolution_met_if_resolved','queue_hours_if_resolved','analyst_hours_if_resolved','requester_wait_hours_if_resolved','approval_wait_hours_if_resolved','elapsed_hours_if_resolved','net_resolution_hours_if_resolved','open_sla_overdue']
with (root/'synthetic-tickets.csv').open('w',newline='') as f:
 writer=csv.DictWriter(f,fieldnames=fields);writer.writeheader()
 for r in rows:
  done=r['status']=='Resolved'; picked=r['picked']<=end
  writer.writerow(dict(ticket_id=r['ticket_id'],category=r['category'],priority=r['priority'],submitted_at=stamp(r['arrival']),picked_up_at=stamp(r['picked']) if picked else '',resolved_at=stamp(r['close']) if done else '',status_at_snapshot=r['status'],pickup_target_hours=r['pickup_target'],resolution_target_net_hours=r['resolution_target'],pickup_eligible=int(r['pickup_eligible']),pickup_met=int(r['pickup_met']) if r['pickup_eligible'] else '',resolution_met_if_resolved=int(r['resolution_met']) if done else '',queue_hours_if_resolved=round(r['queue'],3) if done else '',analyst_hours_if_resolved=round(r['touch'],3) if done else '',requester_wait_hours_if_resolved=round(r['requester_wait'],3) if done else '',approval_wait_hours_if_resolved=round(r['approval_wait'],3) if done else '',elapsed_hours_if_resolved=round(r['close']-r['arrival'],3) if done else '',net_resolution_hours_if_resolved=round(r['net'],3) if done else '',open_sla_overdue=int(r['overdue']) if not done else ''))
groups=[]
burden=sum(r['close']-r['arrival'] for r in closed)
for cat in params:
 c=[r for r in closed if r['category']==cat]; allcat=[r for r in rows if r['category']==cat]
 t=[(r['close']-r['arrival'])/24 for r in c]
 groups.append(dict(category=cat,received=len(allcat),resolved=len(c),share=pct(len(allcat),len(rows)),mean=st.mean(t),median=st.median(t),p90=sorted(t)[math.ceil(.9*len(t))-1],sd=st.stdev(t),burden=pct(sum(r['close']-r['arrival'] for r in c),burden),parts=[st.mean(r[k] for r in c)/24 for k in ['queue','touch','requester_wait','approval_wait']]))
stats=dict(total=len(rows),resolved=len(closed),open=len(opened),pickup_eligible=len(eligible),pickup_met=sum(r['pickup_met'] for r in eligible),resolution_met=sum(r['resolution_met'] for r in closed),overdue=sum(r['overdue'] for r in opened),mean_days=st.mean((r['close']-r['arrival'])/24 for r in closed),groups=groups,statuses=Counter(r['status'] for r in rows),priorities=Counter(r['priority'] for r in rows),monthly=monthly)
assert len(rows)==3600 and len(closed)+len(opened)==len(rows) and sum(stats['statuses'].values())==len(rows) and sum(monthly.values())==len(rows)
assert all(abs(sum(r[k] for k in ['queue','touch','requester_wait','approval_wait'])-(r['close']-r['arrival']))<1e-6 for r in closed)
assert sum(g['received'] for g in groups)==len(rows)
import json
(root/'metrics.json').write_text(json.dumps(stats,indent=2))
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':12,'text.color':'#142c40','axes.edgecolor':'#d8e2e8','figure.facecolor':'white','axes.facecolor':'white','xtick.color':'#486174','ytick.color':'#142c40'})
blue='#1c7896';green='#19856e';orange='#d18444';gray='#8399ac';purple='#7664a5'
# chart 1: baseline diagnostic
fig=plt.figure(figsize=(11,7));fig.text(.06,.94,'Where the lead time accumulates',fontsize=26,weight='bold')
fig.text(.06,.893,'Synthetic 12-month baseline | Closed-ticket averages and incoming volume mix',fontsize=13,color='#486174')
a=fig.add_axes([.27,.47,.65,.31]);ys=list(range(3));left=[0]*3
for i,(label,color) in enumerate(zip(['Queue','Analyst work','Requester wait','Approval wait'],[gray,blue,orange,purple])):
 vals=[g['parts'][i] for g in groups];a.barh(ys,vals,left=left,color=color,height=.55,label=label);left=[x+y for x,y in zip(left,vals)]
a.set_yticks(ys,[g['category'] for g in groups]);a.invert_yaxis();a.set_xlim(0,max(left)*1.23);a.set_xlabel('Mean calendar days from submission to resolution',labelpad=1);a.legend(ncol=4,loc='upper left',bbox_to_anchor=(-.28,1.26),frameon=False,fontsize=10)
for y,v in zip(ys,left):a.text(v+.06,y,f'{v:.1f}d',va='center',weight='bold')
for s in a.spines.values():s.set_visible(False)
a.grid(axis='x',alpha=.2);a.set_axisbelow(True);a.tick_params(length=0)
b=fig.add_axes([.27,.10,.65,.20]);b.barh([y-.17 for y in ys],[g['share'] for g in groups],height=.3,color=blue,label='Share of received tickets');b.barh([y+.17 for y in ys],[g['burden'] for g in groups],height=.3,color=orange,label='Share of summed closed-ticket lead time')
b.set_yticks(ys,[g['category'] for g in groups]);b.invert_yaxis();b.set_xlim(0,100);b.set_xticks([0,25,50,75,100],[f'{i}%' for i in [0,25,50,75,100]])
for y,g in zip(ys,groups):
 b.text(g['share']+1,y-.17,f"{g['share']:.1f}%",va='center',fontsize=10);b.text(g['burden']+1,y+.17,f"{g['burden']:.1f}%",va='center',fontsize=10)
for s in b.spines.values():s.set_visible(False)
b.grid(axis='x',alpha=.2);b.set_axisbelow(True);b.tick_params(length=0);b.legend(loc='upper left',bbox_to_anchor=(-.28,1.25),ncol=2,frameon=False,fontsize=10)
fig.text(.06,.022,'Illustrative simulation only. Summed lead time includes waiting; it is not staff effort or savings.',fontsize=10,color='#486174')
fig.savefig(root/'baseline-diagnostics.png',dpi=170);plt.close(fig)
# chart 2: design flow
fig,ax=plt.subplots(figsize=(11,8));ax.set_xlim(0,1);ax.set_ylim(0,1);ax.axis('off')
fig.text(.06,.94,'From request to auditable decision',fontsize=27,weight='bold');fig.text(.06,.90,'Proposed service-desk workflow | Role-gated transitions and explicit wait states',fontsize=12,color='#486174')
def box(x,y,w,h,title,detail,color='#e8f1f5',fs=13):
 ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=.012,rounding_size=.015',facecolor=color,edgecolor='none'))
 ax.text(x+.02,y+h*.65,title,weight='bold',fontsize=fs,va='center');ax.text(x+.02,y+h*.28,detail,fontsize=10,va='center',color='#486174')
def arrow(p,q,rad=0):
 ax.add_patch(FancyArrowPatch(p,q,arrowstyle='-|>',mutation_scale=16,color='#6a8598',lw=1.5,connectionstyle=f'arc3,rad={rad}'))
box(.22,.80,.56,.12,'1. Validated intake','Category, severity, evidence and requester details')
box(.22,.61,.56,.12,'2. Queue and assign','Routing rules; analyst accepts; ETA recorded')
box(.22,.42,.56,.12,'3. Analyst review','Validate, process, document decision criteria')
box(.01,.22,.40,.12,'4a. Requester clarification','Pause net SLA; retain elapsed clock','#fff1df',12)
box(.59,.22,.40,.12,'4b. Independent approval','Approval timer continues; audit decision','#eee9f6',12)
box(.22,.025,.56,.12,'5. Resolve and close','Standard response, reason code, audit trail','#e1f1e9')
arrow((.5,.80),(.5,.74));arrow((.5,.61),(.5,.55));arrow((.34,.42),(.24,.35));arrow((.66,.42),(.78,.35));arrow((.12,.35),(.26,.43),.32)
arrow((.78,.22),(.67,.147));arrow((.5,.42),(.5,.147))
ax.text(.50,.375,'No additional gate',fontsize=9,color='#486174',ha='center',bbox=dict(boxstyle='round,pad=.2',facecolor='white',edgecolor='none'));ax.text(.07,.39,'Incomplete',fontsize=10,color='#486174');ax.text(.81,.39,'Approval needed',fontsize=10,color='#486174')
fig.text(.06,.025,'All paths are proposed, not deployed. Rejected/returned requests retain their original record; exceptions are logged.',fontsize=10,color='#486174')
fig.savefig(root/'workflow-design.png',dpi=170);plt.close(fig)
# chart 3: dashboard
fig=plt.figure(figsize=(12,9));fig.text(.05,.95,'HR service desk | Operations scorecard',fontsize=27,weight='bold');fig.text(.05,.91,'Entire 2026 intake cohort • Snapshot: 1 Jan 2027 • Synthetic data, not production',fontsize=13,color='#486174')
cards=[('Requests received',f"{len(rows):,}",'12-month cohort'),('Open at cutoff',f"{len(opened):,}",f"{len(closed):,} resolved"),('Pickup SLA',f"{pct(stats['pickup_met'],len(eligible)):.1f}%",f"{stats['pickup_met']:,} / {len(eligible):,} eligible"),('Net resolution SLA',f"{pct(stats['resolution_met'],len(closed)):.1f}%",f"{stats['resolution_met']:,} / {len(closed):,} resolved"),('Open SLA overdue',f"{stats['overdue']:,}",f"{pct(stats['overdue'],len(opened)):.1f}% of open")]
for i,(label,value,detail) in enumerate(cards):
 x=.05+i*.185;y=.73
 fig.patches.append(FancyBboxPatch((x,y),.17,.135,transform=fig.transFigure,boxstyle='round,pad=.006,rounding_size=.01',facecolor='#edf3f7',edgecolor='none'))
 fig.text(x+.01,y+.10,label,fontsize=11,weight='bold');fig.text(x+.01,y+.046,value,fontsize=24,weight='bold',color=blue);fig.text(x+.01,y+.017,detail,fontsize=10,color='#486174')
def horiz(rect,labels,vals,title,color=blue):
 ax=fig.add_axes(rect);ax.barh(range(len(vals)),vals,color=color,height=.52);ax.set_yticks(range(len(vals)),labels,fontsize=10);ax.invert_yaxis();ax.set_xlim(0,max(vals)*1.24)
 for i,v in enumerate(vals):ax.text(v+max(vals)*.015,i,f'{v:,}',va='center',fontsize=10)
 ax.set_title(title,loc='left',weight='bold',fontsize=15,pad=12);
 from matplotlib.ticker import MaxNLocator
 ax.xaxis.set_major_locator(MaxNLocator(integer=True,nbins=5));ax.grid(axis='x',alpha=.15);ax.set_axisbelow(True);ax.tick_params(length=0)
 for s in ax.spines.values():s.set_visible(False)
horiz([.21,.44,.29,.21],[g['category'] for g in groups],[g['received'] for g in groups],'Requests by service')
openstates=['Queued','In review','Waiting for requester','Awaiting approval']
horiz([.72,.44,.24,.21],openstates,[stats['statuses'][x] for x in openstates],'Open by stage',orange)
a=fig.add_axes([.08,.125,.58,.22]);months=[datetime(2026,i,1).strftime('%b') for i in range(1,13)];a.plot(months,[monthly[m] for m in months],color=blue,marker='o');a.set_ylim(0,max(monthly.values())*1.18);a.set_title('Monthly intake',loc='left',weight='bold',fontsize=15,pad=12);a.grid(axis='y',alpha=.2);a.tick_params(length=0,labelsize=10)
for s in a.spines.values():s.set_visible(False)
b=fig.add_axes([.72,.115,.24,.24]);b.axis('off');b.set_title('Escalation queue',loc='left',fontsize=15,weight='bold')
over=sorted([r for r in opened if r['overdue']],key=lambda r:(r['priority'],r['arrival']))
for i,r in enumerate(over[:4]):
 b.text(0,.8-i*.20,f"{r['ticket_id']} | {r['priority']}",weight='bold',fontsize=11);b.text(0,.7-i*.20,r['status'],fontsize=10,color='#486174')
fig.text(.05,.035,'All counts reconcile to the same intake cohort. Pickup includes overdue unassigned requests; resolution excludes open tickets.',fontsize=10,color='#486174')
fig.savefig(root/'operations-dashboard.png',dpi=170);plt.close(fig)
print(json.dumps(stats,indent=2))

