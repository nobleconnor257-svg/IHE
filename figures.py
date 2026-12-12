"""Generate both figures from the CSVs. Requires Matplotlib."""
from pathlib import Path
import csv
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
root=Path(__file__).resolve().parent
def rows(file):
    with (root/'results'/(file+'.csv')).open(encoding='utf8') as stream:
        return list(csv.DictReader(stream))
navy='#203956';teal='#00776F';muted='#44586C';copper='#A64422'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9,'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.spines.bottom':False,'text.color':navy,'axes.labelcolor':navy,'xtick.color':muted,'ytick.color':muted,'xtick.major.size':0,'ytick.major.size':0})
fig,axs=plt.subplots(1,2,figsize=(7.1,2.9),sharey=True)
fig.subplots_adjust(left=.092,right=.977,bottom=.235,top=.82,wspace=.15)
for ax,task,start,last,obs,thr,color in zip(axs,['Dermatology','Art'],[212,735],[376,905],[230,755],[332,867],[navy,teal]):
    data=rows(task+'_by_T')
    xs=[int(r['T']) for r in data if int(r['T'])<=last]
    ys=[float(r['maximum_pp']) for r in data[:len(xs)]]
    top=ys[xs.index(obs)];th=ys[xs.index(thr)]
    ax.set_axisbelow(True);ax.grid(axis='y',color='#D9E1E6',linewidth=.6)
    ax.axhline(0,color='#516274',lw=.9)
    ax.plot(xs,ys,'.',ms=2.5,color=color)
    ax.vlines(obs,-5,top,color=color,lw=.8,ls='--')
    ax.vlines(thr,-5,th,color=copper,lw=.8,ls='--')
    ax.plot(obs,top,'o',ms=5,color=color);ax.plot(thr,th,'D',ms=4.8,color=copper)
    ax.annotate(f'{obs} in table',(obs,top),xytext=(8,-10),textcoords='offset points',color=color,fontsize=8.8)
    ax.annotate(f'{thr} first positive',(thr,th),xytext=(-5,12),ha='right',textcoords='offset points',color=copper,fontsize=8.8)
    ax.set_title(task,loc='left',fontweight='bold',pad=7,fontsize=10.5,color=color)
    ax.set_xlim(start-4,last+2);ax.set_ylim(-5,2);ax.set_yticks([-4,-2,0,2])
    ax.set_xticks([start,260,300,340,375] if start==212 else [735,780,820,860,900])
    ax.tick_params(labelsize=8.6)
axs[0].set_ylabel('Upper limit of D (points)',fontsize=9)
fig.text(.53,.045,'Trials that changed correctness, T',ha='center',fontsize=9.4)
fig.savefig(root/'thresholds.png',dpi=430,facecolor='white');plt.close(fig)
fig,ax=plt.subplots(figsize=(7.15,3.6))
fig.subplots_adjust(left=.307,right=.945,top=.842,bottom=.175)
data=rows('precision')
kinds=[('exact','0'),('1','1'),('1','0'),('0','exact'),('0','0')]
labels=['Exact counts / whole %','Tenths / tenths','Tenths / whole %','Whole % / exact count','Whole % / whole %']
ax.set_axisbelow(True);ax.grid(axis='x',lw=.65,color='#D8E0E4')
ax.axvline(0,color=navy,lw=.9)
for k,task,col,off,mk in [(0,'Dermatology',navy,.146,'o'),(1,'Art',teal,-.146,'s')]:
    for j,(dm,dt) in enumerate(kinds):
        v=next(x for x in data if x['task']==task and x['margins_decimals']==dm and x['T_decimals']==dt)
        a,b=float(v['low_pp']),float(v['high_pp'])
        pos=4-j+off
        ax.plot([a,b],[pos]*2,marker=mk,ms=3.55,lw=1.85,c=col,clip_on=False,label=task if j==0 else None)
        ax.text(max(b+.36,.47) if b> -1 else b+.36,pos,f'{b:+.2f}'.replace('-','−'),va='center',fontsize=8.2,color=col if b<0 else copper,fontweight='bold' if b>0 else 'normal')
ax.set_yticks(range(4,-1,-1),labels,fontsize=8.6)
ax.set_xlim(-17.3,2.55);ax.set_ylim(-.53,4.52);ax.set_xticks([-16,-12,-8,-4,0])
ax.set_xlabel('Repair rate minus loss rate (percentage points)',fontsize=9.2,labelpad=6)
ax.legend(frameon=False,ncol=2,loc='lower left',bbox_to_anchor=(0,1.012),borderaxespad=0,fontsize=9.2)
fig.text(.012,.89,'Accuracy / changes',size=9.4,weight='bold')
fig.savefig(root/'precision.png',dpi=430,facecolor='white');plt.close(fig)
