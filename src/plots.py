from pathlib import Path
from study import S
import csv
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from matplotlib.ticker import MaxNLocator
P=Path(__file__).resolve().parent
families={f.name for f in fm.fontManager.ttflist}
cn=next((v for v in ['SimSun','Noto Serif CJK SC','Noto Serif CJK JP','Microsoft YaHei','SimHei','Songti SC'] if v in families),'serif')
plt.rcParams.update({'font.family':cn,'font.size':8,'legend.fontsize':7,'axes.linewidth':.65,'xtick.direction':'in','ytick.direction':'in','lines.linewidth':1,'legend.frameon':False,'axes.unicode_minus':False,'mathtext.fontset':'stix','svg.fonttype':'path'})
def output(f,ax,name):
    ax.spines[['right','top']].set_visible(False)
    ax.tick_params(length=2.4,width=.6)
    f.subplots_adjust(left=.165,right=.97,top=.94,bottom=.23)
    for ext in ['svg','png']:
        f.savefig(P/(name+'.'+ext),dpi=600)
    plt.close(f)
f,ax=plt.subplots(figsize=(3.14,1.85))
for s,sty,label,m in [(0,'--','宽窗口','o'),(S,'-','JCWS','s')]:
    t=s; xs=[]
    for a in [4000]*6+[26000]*6:
        t=max(a,t)+1184
        xs.append(t/1000)
    ax.plot(range(1,13),xs,color='k',linestyle=sty,marker=m,ms=3.2,mfc='white',mew=.7,label=label)
ax.set(xlim=(.5,12.5),xticks=range(1,13),ylim=(0,36),yticks=range(0,36,5),xlabel='按到达顺序排列的反馈帧序号 $i$',ylabel='完成时刻 $F_i$ / μs')
ax.legend(loc='lower right',handlelength=2.4)
output(f,ax,'figure2')
with open(P/'atas_compare.csv',encoding='utf8') as r: data=list(csv.DictReader(r))
f,ax=plt.subplots(figsize=(3.14,2.22))
for common,key,sty,marker,label in [('0','compact_pct','-','o','JCWS，独立'),('1','compact_pct','--','s','JCWS，共同'),('0','atas_pct','-.','^','ATAS，独立'),('1','atas_pct',':','D','ATAS，共同')]:
    z=[r for r in data if r['shared']==common]
    ax.plot([int(r['jitter_us']) for r in z],[float(r[key]) for r in z],color='k',ls=sty,ms=3,marker=marker,mfc='white',mew=.7,label=label)
ax.set(xlim=(3.5,18.5),ylim=(0,106),xticks=range(4,19,2),yticks=range(0,101,20),xlabel='第二组到达区间宽度 $J$ / μs',ylabel='按时到齐率 / %')
ax.legend(loc='lower left',bbox_to_anchor=(-.025,.00),handlelength=2.1,labelspacing=.19,borderpad=.2)
output(f,ax,'figure3')
