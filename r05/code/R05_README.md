# R05/C07 — reproducible decision-margin audit
Original implementation CC0. This is a computational study of **matched empirical support**, not a technology-level causal claim or a prediction. No restricted DKASC records, derived rows, manuscript or private witnesses are published.
## Environment
Python 3.12; install pinned requirements. Node 22 or compatible for browser tests.
## Source acquisition
- DKASC Alice Springs arrays 19/20, archived annual 2021–2023 CSVs (operator terms apply). Download from https://www.dkasolarcentre.com.au/download?location=alice-springs; put original bytes at `../private_sources/asp2021.csv`, `asp2022.csv`, `asp2023.csv`. Hashes and channel names are in field_tv.py. Do not mix AC and DC or bypass source terms.
- Jakarta: Mendeley Data V1 doi:10.17632/sk24tnxkr8.1 (CC BY 4.0), Download All archive as `../private_sources/sk24tnxkr8.zip`. Important: observe actual file coverage, not metadata description.
- PKINN: Mendeley Data V1 doi:10.17632/ckbnb4vmv9.1 (CC BY 4.0), Download All archive as `../private_sources/ckbnb4vmv9.zip`. Use only same-site, unique matched times and shared weather checks. NREL corrected STC references `CharacterDataForPVModels 9-26-14.xlsx` (NREL/TP-5200-61610, doi:10.2172/1130632), archived as `../private_sources/nrel_original.xlsx`. Hash gates for Mendeley contents in script.
- Inputs not included. Site-specific source-derived outputs remain in private local results; consult source licenses/terms.
## Run
From r05/code:
```sh
python field_tv.py
python run_hierarchical_field.py
python extended_field.py
python cap_certificate.py
python external_field.py
python joint_tv.py
```
The first two regenerate the baseline and hierarchical regression needed by extended_field. Complete-day resampling keeps paired rows together. For local analysis, load `r05_local_resolution_import.csv` at the public app; select the year and resolution. No input is uploaded. The app displays the largest changes rather than all rows.
- Pairwise first loss has an exact rational certificate, with independent LP checks; general multi-alternative co-lead LP uses numerical HiGHS and witness feasibility checks. Pairwise thresholds need not give the joint threshold. Run `python joint_tv.py` for a strict rational example.
- The reference distribution is uniform over admitted support. The 2× density/daily cap is a declared sensitivity, not a fitted physical limit; daily models fix within-day mixtures. Bootstrap percentiles are conditional on observed days and are not forecast confidence.
