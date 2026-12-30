"""Draw the exact projected lines from Section 6, without orbit integration."""
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import FormatStrFormatter
import numpy as np
from datetime import datetime, timezone

out=Path(__file__).resolve().parents[1]/'paper'/'corner.pdf'
plt.rcParams.update({'font.family':'serif','font.serif':['DejaVu Serif'],
    'font.size':8.6,'mathtext.fontset':'cm','axes.linewidth':.6,
    'xtick.direction':'out','ytick.direction':'out','pdf.fonttype':42,
    'axes.spines.right':False,'axes.spines.top':False})
ink='#17354b'
b='#125f83'
o='#9c421f'
ink2='#405361'
Q=-2.5
fig,(ax,bu)=plt.subplots(1,2,figsize=(6.15,2.52))
fig.subplots_adjust(left=.085,right=.977,top=.858,bottom=.206,wspace=.355)
x=np.linspace(-.050,0,500)
y=np.sqrt(1-x*x)
ax.fill_between(x,y,1.065,color='#ecf2f3')
ax.plot(x,y,c=ink2,lw=1)
ax.plot([0,0],[1,1.065],c=ink2,lw=1)
ax.set(xlim=(-.05,.006),ylim=(.991,1.047))
ax.set_aspect('equal')
for p,color,sty in [(0.39,b,'-'),(.40,ink,(0,(3,1.7))),(.41,o,'-')]:
    xend=min(0,(1+p*Q)/(p+Q))
    x=np.linspace(-.05,xend,500)
    y=np.sqrt((p-x)*(x-Q))
    ax.plot(x,y,color=color,lw=1.25,ls=sty)
    ax.scatter([xend],[y[-1]],s=15,facecolor=color,zorder=3)
    k=290
    ax.annotate('',xy=(x[k+30],y[k+30]),xytext=(x[k],y[k]),
        arrowprops=dict(arrowstyle='-|>',shrinkA=0,shrinkB=0,color=color,lw=.7,mutation_scale=9))
ax.text(-.034,.9932,r'$m=0$',ha='center',color=ink2,fontsize=9.6)
ax.text(.0048,1.032,r'$v=0$',ha='center',va='center',color=ink2,rotation=90,fontsize=9.6)
ax.text(.0013,.9973,r'$i$',color=ink,fontsize=10)
ax.set_xticks([-.04,-.02,0])
ax.set_yticks([1,1.02,1.04])
ax.set_xlabel(r'$\xi$',labelpad=.1,fontsize=10.6)
ax.set_ylabel(r'$\upsilon$',rotation=0,labelpad=5,fontsize=10.6)
ax.set_title('(a)  The last approach',loc='left',pad=7,color=ink,fontsize=9.4)
p=np.linspace(.39,.41,250)
bu.plot(p,(Q**2-1)/(1-p*p),c=b,lw=1.55)
bu.plot(p,-Q/p,c=o,lw=1.55)
bu.scatter([.4],[6.25],s=16,color=ink,zorder=3)
bu.axvline(.4,color=ink2,lw=.65,ls=(0,(3,2)))
bu.text(.408,6.32,r'$t_m$',ha='center',color=b,fontsize=11)
bu.text(.408,6.075,r'$t_v$',ha='center',color=o,fontsize=11)
bu.set(xlim=(.389,.411),ylim=(6.04,6.46))
bu.set_yticks([6.1,6.2,6.3,6.4])
bu.set_xticks([.39,.4,.41])
bu.xaxis.set_major_formatter(FormatStrFormatter('%.2f'))
bu.set_title('(b)  Arrival parameters',loc='left',pad=7,color=ink,fontsize=9.4)
bu.set_xlabel(r'$P$',labelpad=.1,fontsize=10.6)
bu.set_ylabel(r'$t$',rotation=0,labelpad=6,fontsize=10.6)
for a in (ax,bu):
    a.tick_params(axis='both',labelsize=7.6,colors=ink2,length=3,width=.6,pad=3)
    for sp in a.spines.values():sp.set_color(ink2)
fig.savefig(out,metadata={'Title':'Unfolded arrival at a right corner', 'CreationDate':None,
    'ModDate':None, 'Author':'L1nD1N and OpenAI Codex'})
plt.close(fig)
