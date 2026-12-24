# PV Rank Robustness Audit — R01 research prototype

A reproducible decision-margin audit using the published numerical inputs in Tables 4–5 of [Malkawi et al., Energies 19(16), 3908 (2026)](https://doi.org/10.3390/en19163908). The original paper used a distinct bipolar fuzzy Einstein aggregation. This implementation **does not claim to replicate that operator**.

The proposed audit compares alternative monotone transformed utilities: U_i(p)=sum_j v_j x_ij^p, p=1,2,3. Each score varies independently by epsilon, clipped to [0,1]. Each weight is multiplied by a factor in [1-rho,1+rho] and renormalized. The parameters are declared sensitivity inputs, not empirically calibrated error bars.

For each ordered pair, monotonicity allows exact entry extrema. The remaining normalized-weight problem is linear-fractional over a five-dimensional box. With positive denominator, sequentially fixing coordinates at endpoints attains both extrema; 32 weight vertices suffice. An alternative is strictly guaranteed best only if every pairwise lower margin is positive. Otherwise the method abstains. A non-excluded alternative is not necessarily a jointly attainable winner.

Run:
```sh
python -m unittest -v
python audit.py
```
No external packages required. Exact rational arithmetic; browser demo uses exact integer cross-products for its discrete controls. Open index.html to run the offline app. results.csv contains 84 stress settings x 6 ordered pair bounds (504 rows). All score/radius results must be interpreted conditionally, not as field validation or a final procurement recommendation.

Source data: article CC BY 4.0; retain citation; no license change to source data. Original prototype code is offered under CC0 1.0 Universal (https://creativecommons.org/publicdomain/zero/1.0/). Bibliographic citations belong to their respective works. No unpublished data or manuscript is included.

R01 status: proof and comparator demonstration; parent supplementary spreadsheet/formulas, full nonlinear replication, empirically motivated uncertainty sets, external tests, related-work novelty audit, conference manuscript and author approval remain pending.

## Online application

- [GitHub Pages application](https://shaikhamalkawi-ux.github.io/pv-exact-decision-margin-audit/) — verified live 25 December 2026.
- [Mirror R01 prototype](https://pv-rank-robustness-audit.earnedcarat3.chatgpt.site)
- [Public source repository](https://github.com/shaikhamalkawi-ux/pv-exact-decision-margin-audit)

This is a pilot research artifact; no conference manuscript or acceptance is represented.
