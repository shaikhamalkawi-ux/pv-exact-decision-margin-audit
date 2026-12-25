# PV Decision-Margin Audit — R05 / C07
[Open the updated total-variation certificate](https://shaikhamalkawi-ux.github.io/pv-exact-decision-margin-audit/tv.html)

R05/C07 adds retrospective 2021 validation, fine and daily resolutions, capped reweighting and day-block resampling, multi-alternative joint co-lead LP and external source audits. See [R05 reproduction guide](r05/code/R05_README.md). All raw data and source-derived private field results and witnesses are excluded. The app accepts locally generated private inputs and never uploads them. The executable joint example distinguishes pairwise and common-weight tie thresholds. Older releases remain in Git history and r04/r03 directories.

## Previous R04 / C06 release
[Open the application](https://shaikhamalkawi-ux.github.io/pv-exact-decision-margin-audit/) | [Total-variation certificate](https://shaikhamalkawi-ux.github.io/pv-exact-decision-margin-audit/tv.html)
R04 adds exact probability-simplex total-variation decision margins and first-loss radii, with an explicit distinction between grouped regimes and record-level support. A private research experiment uses independent Australian PV measurements; no raw or derived DKASC field results are bundled in this public release. Download from the operator under its terms and run the pipeline locally.
## Reproduction
- `r04/code/tv_certificate.py`: exact rational lower/upper and first-loss algorithms.
- `r04/code/field_tv.py`: independent field ingestion, strict hash gates, aggregation, sensitivity and transport decomposition. See [source instructions](r04/code/FIELD_SOURCE.md).
- `r04/code/test_tv.py`: independent LP and exact witness checks; requires scipy and numpy.
- `r04/code/test_tv_browser.py`: Python/Node parity tests (Node.js required).
- `r04/code/verify_field.py`: independent field LP and exact coarsening-gap verification after local regeneration.
- `tv.html`: local CSV import, exact BigInt audit and witnesses. Default published Madinah example, not DKASC data. The local import does not transmit the input.
- Previous independent and shared-regime work: [R03 source and instructions](r03/code/SOURCE.md), [R03 app](r03/index.html). Older versions remain in Git history.
All original implementation CC0; source material subject to its owners' terms. No unpublished manuscripts or restricted data distributed. No calibrated physical error, future-probability or procurement claim.
