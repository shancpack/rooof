# rooof

Finds Salt Lake County homes whose roofs likely need replacing, removes homes with a
recorded re-roof, and prepares them for direct mail.

## Plan

1. **Target list** (this stage): residential parcels + building permits + hail history → `data/candidates.csv`.
2. **Roof scoring**: aerial imagery per parcel, scored by a vision model; hand-check ~200 homes.
3. **Direct mail**: Lob postcards with QR code / tracking number; each batch approved before sending.
4. **Automation**: monthly scheduled run and a simple report.

## Data sources (step 1)

| Source | What we use | Status |
| --- | --- | --- |
| UGRC `Parcels_SaltLake_LIR` (ArcGIS feature service) | address, year built, property class, value, location | schema per UGRC LIR spec, not yet test-pulled |
| NOAA SPC daily hail reports | hail ≥ 1" near each home in the last N years | format known, not yet test-pulled |
| Building permits (Salt Lake City + other cities) | drop homes re-roofed recently | **source not confirmed yet**; loader takes a CSV export |

Note: the LIR parcel layer has no owner names, so mail goes to "Current Resident" at the
property address unless we add county assessor owner data later.

## Run

```bash
pip install -r requirements.txt
python -m roofleads.parcels      # -> data/parcels.csv
python -m roofleads.hail         # -> data/hail.csv
python -m roofleads.candidates   # -> data/candidates.csv (uses data/permits.csv if present)
```

The cloud environment / machine running this must be allowed to reach
`services1.arcgis.com` and `www.spc.noaa.gov`.
