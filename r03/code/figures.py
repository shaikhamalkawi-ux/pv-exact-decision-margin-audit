"""Rebuild publication charts from generated CSV outputs."""
from pathlib import Path
import numpy as np,pandas as pd,matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
base=Path(__file__).resolve().parent.parent
(base/"manuscript").mkdir(exist_ok=True)
plt.rcParams.update({"font.size":9,"axes.labelsize":9,"legend.fontsize":7.6,"pdf.fonttype":42,"font.family":"DejaVu Sans"})
t=pd.read_csv(base/"results/thresholds.csv")
from fractions import Fraction
t["r"]=t.rho.map(lambda x:float(Fraction(x)))
fig,ax=plt.subplots(figsize=(3.45,2.45))
for case,label,c,style in [("parent","Desert baseline","#125d8c","o-"),("qatar","Qatar systems","#b4671d","s--"),("jrc","JRC modules","#1c8264","^-")]:
    s=t[(t.case==case)&(t.p==1)]
    ax.plot(s.r*100,(s.low+s.high)/2*100,style,label=label,color=c,lw=1.5,ms=4)
ax.set(xlabel="Relative weight radius (%)",ylabel="First-loss score radius (%)")
ax.grid(alpha=.23);ax.legend(frameon=False);fig.tight_layout(pad=.5);fig.savefig(base/"manuscript/threshold.pdf");plt.close(fig)
m=pd.read_csv(base/"results/monte_carlo.csv");m=m[(m.p==1)&(m.seed==132)]
fig,ax=plt.subplots(figsize=(3.45,2.45))
ax.plot(m.epsilon*100,m.exact_lower_HJT_margin,"o-",label="Exact worst margin",c="#b4671d",lw=1.6,ms=4)
ax.plot(m.epsilon*100,m.sample_min_HJT_margin,"s--",label="Sample minimum (100k)",c="#125d8c",lw=1.6,ms=4)
ax.axhline(0,c="#333333",lw=.9);ax.fill_between(m.epsilon*100,m.exact_lower_HJT_margin,0,where=m.exact_lower_HJT_margin<0,color="#e9bd9d",alpha=.3)
ax.set(xlabel="Absolute score radius (%)",ylabel="HJT worst rival margin")
ax.grid(alpha=.2);ax.legend(frameon=False);fig.tight_layout(pad=.5);fig.savefig(base/"manuscript/margins.pdf");plt.close(fig)
