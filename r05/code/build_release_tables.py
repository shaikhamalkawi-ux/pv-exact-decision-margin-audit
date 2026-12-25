from pathlib import Path
import json,csv
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[1];O=ROOT/'results';M=ROOT/'manuscript'
X=json.loads((O/'r05_extended_summary.json').read_text()); E=json.loads((O/'r05_external_summary.json').read_text())
Y=['2021','2022','2023'];f=lambda v,k=6:'none' if v is None else f'{v:.{k}f}'
def tab(caption,label,header,rows,cols,fn):
 out=r'\begin{table}[t]\caption{'+caption+r'}\label{'+label+r'}\centering\footnotesize'+'\n'+r'\begin{tabular}{'+cols+r'}\toprule'+'\n'+header+r'\\\midrule'+'\n'
 out+='\n'.join(' & '.join(map(str,r))+r'\\' for r in rows)+r'\bottomrule\end{tabular}\end{table}'+'\n';(M/fn).write_text(out)
tab('DKASC comparison: nominal power difference in percentage points (pp); first loss in TV. None means unreachable on $[0,1]$.','tab:field','Statistic & 2021 & 2022 & 2023',[
['Admitted']+[f"{X[y]['counts']['admitted']:,}" for y in Y],
['Negative records']+[str(X[y]['counts']['negative']) for y in Y],
['Nominal (pp)']+[f(X[y]['nominal']*100,3) for y in Y],
['Record first loss']+[f(X[y]['record_first_loss']) for y in Y],
['Nine-cell first loss']+[f(X[y]['coarse']['first_loss']) for y in Y],
['Fine first loss']+[f(X[y]['fine']['first_loss']) for y in Y],
['Daily first loss']+[f(X[y]['day']['first_loss']) for y in Y]],'lrrr','r05_field_table.tex')
tab('Practical-weight sensitivity; daily weights capped at twice nominal; block bootstrap percentile interval conditional on finite loss.','tab:cap','Measure & 2021 & 2022 & 2023',[
['Tie max mass']+[f(X[y]['tie_max_weight'],4) for y in Y],
['Cap2 lower at $r=1$ (pp)']+[f(X[y]['record_cap2_at_one']*100,2) for y in Y],
['Daily cap2 first loss']+[f(X[y]['daily_cap2_first_loss'],4) for y in Y],
['Loss bootstrap 2.5 pct']+[f(X[y]['bootstrap']['loss_ci_conditional_finite'][0],4) for y in Y],
['Loss bootstrap 97.5 pct']+[f(X[y]['bootstrap']['loss_ci_conditional_finite'][1],4) for y in Y],
['Finite draws / 500']+[X[y]['bootstrap']['finite_loss_reps'] for y in Y]],'lrrr','r05_cap_table.tex')
C=E['Cocoa']['levels'];names=['xSi12922','mSi0166']; rows=[]
for level in ('record','coarse','fine','day'):
 el=C[level];rows.append([level,el['cells']]+[f(el['candidates'][n]['joint'],4) for n in names])
tab('Cocoa joint co-lead radius for challengers to the nominal HIT leader; none indicates infeasible. Jakarta: bifacial leads and both challengers infeasible at all levels.','tab:external','Level & Contexts & xSi & mSi',rows,'lrrr','r05_external_table.tex')
fig,axes=plt.subplots(1,3,figsize=(10,3.1),sharey=True)
G=list(csv.DictReader((O/'r05_resolution_grid.csv').open()))
style={'record':('Record','#b33b35','-'),'coarse':('9 cells','#276e9a','-'),'fine':('Fine cells','#489a77','--'),'day':('Day means','#774ca1',':'),'record_cap2':('Record cap2','#d18a28','-.')}
for ax,y in zip(axes,Y):
 for k,(lab,color,ls) in style.items():
  u=[v for v in G if v['year']==y and v['level']==k];ax.plot([float(v['r']) for v in u],[float(v['lower'])*100 for v in u],color=color,ls=ls,marker='o',ms=2,label=lab)
 ax.axhline(0,c='0.4',lw=.7);ax.set_title(y);ax.set_xlabel('TV radius');ax.grid(alpha=.18);ax.set_xlim(0,1)
axes[0].set_ylabel('Worst contrast (pp)');handles,labels=axes[0].get_legend_handles_labels();fig.legend(handles,labels,loc='lower center',ncol=5,frameon=False,fontsize=8);fig.tight_layout(rect=(0,.11,1,1));fig.savefig(M/'r05_curves.pdf',bbox_inches='tight');plt.close(fig)
# Supplement tables
def s_table(title,headers,rr,cols):
 return r'\subsection*{'+title+'}\n'+r'\begin{center}\small\begin{tabular}{'+cols+r'}\toprule'+'\n'+' & '.join(headers)+r'\\\midrule'+'\n'+'\n'.join(' & '.join(map(str,r))+r'\\' for r in rr)+r'\bottomrule\end{tabular}\end{center}'+'\n'
ss=''
keys=['source_rows','bad_time','outside_calendar_year','off_clock','missing_clock_rows','invalid_a','invalid_b','missing_or_invalid','outside_environment_gate','outside_power_gate','admitted','days','negative','zero_a','zero_b','near_nominal_a','near_nominal_b']
ss+=s_table('Source and matched accounting',['Category']+Y,[[k.replace('_',' ')] + [str(X[y]['counts'][k]) for y in Y] for k in keys],'lrrr')
ss+=s_table('Exact record first-loss certificates',['Year','Exact rational radius','Max weight','Changed records'],[[y,X[y]['record_first_loss_exact'],f(X[y]['tie_max_weight'],7),X[y]['tie_changed_rows']] for y in Y],'llrr')
ss+=s_table('Practical and sensitivity diagnostics',['Metric']+Y,[
['Fine occupied cells']+[X[y]['fine']['cells'] for y in Y],
['Minimum fine cell count']+[X[y]['fine']['min_count'] for y in Y],
['Daily first loss']+[f(X[y]['day']['first_loss']) for y in Y],
['Daily cap2 first loss']+[f(X[y]['daily_cap2_first_loss']) for y in Y],
['Rise above tie (TV)']+[f(X[y]['reverse_r']) for y in Y],
['Reversal margin (pp)']+[f(X[y]['reverse_margin']*100,5) for y in Y],
['Cap2 at unit radius (pp)']+[f(X[y]['record_cap2_at_one']*100,5) for y in Y],
['Near-rated exclusion count']+[X[y]['exclude_near_nominal_proxy']['n'] for y in Y],
['Near-rated exclusion loss']+[f(X[y]['exclude_near_nominal_proxy']['first_loss']) for y in Y]],'lrrr')
ss+=s_table('Full-day bootstrap',['Year','Days','Nominal CI (pp)','Loss CI (finite)','Finite / 500'],[[y,X[y]['bootstrap']['days'],', '.join(f(100*v,4) for v in X[y]['bootstrap']['nominal_ci']),', '.join(f(v,5) for v in X[y]['bootstrap']['loss_ci_conditional_finite']),X[y]['bootstrap']['finite_loss_reps']] for y in Y],'lrrrr')
ss+=s_table('Cocoa normalized nominal means',['Level','N','xSi','mSi','HIT'],[[k,z['cells'],*[f(v,6) for v in z['nominal'].values()]] for k,z in C.items()],'lrrrr')
ss+=s_table('Cocoa pairwise-to-joint audit',['Level','Candidate','Pair with xSi/mSi','Pair with HIT','Joint'],[[lev,'xSi' if n==names[0] else 'mSi',f(list(z['candidates'][n]['pair'].values())[0]),f(list(z['candidates'][n]['pair'].values())[1]),f(z['candidates'][n]['joint'])] for lev,z in C.items() for n in names],'llrrr')
ss+=s_table('Cocoa source alignment and normalization',['Module','Rows','Unmatched','STC W','VI P99 W'],[[k.replace('_',r'\_'),v['rows'],E['Cocoa']['unmatched_each'][k],f(v['STC_corrected_W'],2),f(v['VI_abs_error_p99_W'],4)] for k,v in E['Cocoa']['files'].items()],'lrrrr')
(M/'r05_supp_tables.tex').write_text(ss)
