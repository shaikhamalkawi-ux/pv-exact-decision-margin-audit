"""Vector publication chart: measured retention tradeoff and exact decision phases."""
from pathlib import Path
from fractions import Fraction as F
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from madinah import *
from structured import *
base=Path(__file__).resolve().parent.parent;out=base/"manuscript";out.mkdir(exist_ok=True)
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":8,"axes.spines.top":False,"axes.spines.right":False,"pdf.fonttype":42})
fig,axs=plt.subplots(1,2,figsize=(7.05,2.65),layout="constrained")
x=np.arange(4);dust,heat=differences(X,0,1)[0]
ax=axs[0];ax.bar(x-.18,[100*float(v) for v in dust],.35,label="Dust retention",color="#ae7839")
ax.bar(x+.18,[100*float(v) for v in heat],.35,label="Thermal retention",color="#256b86")
ax.axhline(0,color="#343c43",lw=.9);ax.set_xticks(x,["Low","Med-low","Med-high","High"])
ax.set_ylabel("Mono − poly retention (pp)");ax.set_title("(a) Published field losses");ax.legend(loc="upper right",fontsize=7,frameon=False)
ax=axs[1];rr=np.linspace(0,.5,201);lo=[];hi=[]
for r in rr:
 il,ih=intervals(X,W,F(str(r)),0,1);lo.append(float(il[1]) if il else 0);hi.append(float(ih[0]) if ih else 1)
ax.fill_between(rr,0,lo,color="#b7ddd5",label="Mono guaranteed")
ax.fill_between(rr,lo,hi,color="#f0dfbf",label="No strict guarantee")
ax.fill_between(rr,hi,1,color="#cbd5e4",label="Poly guaranteed")
ax.plot(rr,lo,color="#146e68",lw=1.3);ax.plot(rr,hi,color="#5d7697",lw=1.3)
ax.scatter([.2],[.6],s=20,marker="o",c="#1e2529",zorder=4,label="Worked case")
ax.set(xlabel="Relative band-weight radius",ylabel="Dust-importance share",xlim=(0,.5),ylim=(0,1));ax.set_title("(b) Exact fixed-importance decision phases")
ax.legend(loc="upper left",fontsize=6.5,frameon=False)
fig.savefig(out/"madinah_phases.pdf");plt.close(fig)
