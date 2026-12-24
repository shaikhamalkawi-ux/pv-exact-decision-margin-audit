# PV Decision-Margin Audit — R03

Public interactive app: https://shaikhamalkawi-ux.github.io/pv-exact-decision-margin-audit/

Exact rational decision-margin bounds for published photovoltaic evidence. R03 adds the independently published [Madinah field study](https://doi.org/10.3390/su152014831), Tables 1–2, using 16 reported dust/temperature loss values in four ordinal irradiation bands. It introduces shared environment-band weights, uncertain dust importance, exact importance intervals, and two relaxation comparisons. Field data are published summaries, not raw monitoring records. The model is a conditional sensitivity audit, not a procurement or physical-performance guarantee.

## Reproduce R03
Clone the repository, then from `r03/code`:

```bash
python -m pip install -r requirements.txt
python test_exact.py
python run.py
python verify_results.py
python run_structured.py
python audit_relax.py
python precision_sensitivity.py
node test_browser.js
node test_structured_browser.js
python figures.py
python figures_structured.py
```

The scripts generate the full exact CSVs in `r03/results`. Published summaries and source mapping are included. The HTML app uses exact BigInt and exposes the original evidence cases plus shared-regime Madinah. Group-specific relaxation and heterogeneous printed-digit stress tests are in Python. Source-specific limitations: dust and heat were separate field experiments; ordinal bands are not contemporaneous measurements; no observed weights or calibrated uncertainty. Prior R02 and R01 code retained in their respective folders and Git history. [R02 app snapshot](r02/index.html).

Original code CC0; source facts credited to their respective publications. No unpublished manuscripts or restricted raw data are distributed.
