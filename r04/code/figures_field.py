from pathlib import Path
import csv,json
from fractions import Fraction as F
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
root=Path(__file__).resolve().parents[1]; data=list(csv.DictReader((root/'results/field_tv_grid.csv').open())); s=json.loads((root/'results/field_summary.json').read_text())
fig,ax=plt.subplots(1,2,figsize=(7.05,2.6),sharey=True)
for a,y in zip(ax,['2022','2023']):
 for model,sty,c in [('regime','--','#007F73'),('record','-','#8B3E1E')]:
  x=[z for z in data if z['year']==y and z['epsilon']=='0' and z['model']==model]
  a.plot([float(F(z['tv'])) for z in x],[100*float(z['lower']) for z in x],sty,marker='o',ms=3,color=c,label='9 regime means' if model=='regime' else 'Observed records')
 a.axhline(0,color='black',lw=.8); a.axvline(s[y]['record_first_loss'],color='#8B3E1E',alpha=.6,ls=':'); a.text(s[y]['record_first_loss']+.025,-13 if y=='2022' else -5,f'r* = {s[y]["record_first_loss"]:.3f}',fontsize=8,color='#8B3E1E')
 a.set(title=y,xlabel='TV radius',xlim=(0,1),ylim=(-17,15));a.grid(alpha=.22);a.legend(loc='upper right',fontsize=7,frameon=False)
ax[0].set_ylabel('Worst contrast (percentage points)')
(root/'manuscript').mkdir(exist_ok=True)
fig.tight_layout();fig.savefig(root/'manuscript/field_tv.pdf',bbox_inches='tight')
