# Real field data goes here

Put your real sample table and the GEE export here (this folder is git-ignored
except for the template, so raw data stays out of version control unless you
choose to publish it).

1. Fill in `samples_template.csv` with real lat, lon, turbidity, and TSS values.
2. Upload it to Google Earth Engine and run `gee/gee_s2_matchup.js`.
3. Save the export as `padma_s2_matchups.csv` here.
4. Run `python scripts/run_pipeline.py --input data/field/padma_s2_matchups.csv`.

Note: the GEE export must contain your in situ columns (`turb_ntu`, `tss_mgl`),
which the script carries through from the uploaded table.
