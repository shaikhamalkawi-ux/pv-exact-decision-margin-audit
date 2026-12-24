# Exact Decision-Margin Audit (R02)

Public, reproducible computational companion for photovoltaic technology-selection sensitivity. [Live application](https://shaikhamalkawi-ux.github.io/pv-exact-decision-margin-audit/).

R02 adds a sorted rational endpoint algorithm, exact verification of joint-winner feasibility/exclusion certificates, three published evidence cases and a synthetic counterexample. The browser calculates exact pairwise bounds; use Python for joint certificates. Neither is a calibrated physical uncertainty model.

## Reproduce
```bash
cd r02/code
python -m pip install -r requirements.txt
python test_exact.py
python run.py
python verify_results.py
node test_browser.js
python figures.py
```
Results are generated under r02/results. See [input provenance and scope](r02/code/SOURCE.md). Original code CC0; third-party facts retain their source attribution. No unpublished paper, proprietary raw data or third-party documents are distributed. Previous R01 retained in Git history and [R01 app](r01/index.html).
