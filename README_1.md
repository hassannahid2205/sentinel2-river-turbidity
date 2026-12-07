# sentinel2-river-turbidity

A reproducible pipeline for estimating **turbidity (NTU)** and **total suspended solids (TSS, mg/L)** in rivers from **Sentinel-2** imagery, calibrated against in situ measurements and validated with **leave-one-date-out cross-validation**. Developed for the Padma River at Rajshahi, Bangladesh.

> **Project status: pipeline complete and tested; real field campaign in progress.**
> The repository currently contains a clearly labeled **synthetic** dataset used only to verify that the code runs. **No real results are reported yet.** See [Results](#results).

## What is here

| Component | Purpose |
|---|---|
| `gee/gee_s2_matchup.js` | Google Earth Engine script: cloud/water masking, band and index extraction at sample points |
| `src/s2turb/` | Python package: data loading, models, grouped cross-validation, synthetic generator |
| `scripts/run_pipeline.py` | Fits models, writes metrics and validation plots |
| `scripts/make_synthetic_data.py` | Regenerates the synthetic demo file |
| `tests/` | Unit tests (pytest) |
| `docs/` | Methods and field protocol |
| `data/synthetic/` | **Synthetic demo data (not real measurements)** |
| `data/field/` | Place for real field data (git-ignored except template) |

## Quick start

```bash
git clone https://github.com/hassannahid2205/sentinel2-river-turbidity.git
cd sentinel2-river-turbidity
pip install -r requirements.txt
pytest                      # run the tests
python scripts/make_synthetic_data.py
python scripts/run_pipeline.py \
  --input data/synthetic/SYNTHETIC_matchups_DEMO_ONLY.csv --demo
```

Demo outputs are saved to `results/` with a `DEMO_SYNTHETIC_` prefix and a warning on every plot.

## Running on real data

1. Collect water samples within +/-1-2 days of a Sentinel-2 overpass; measure turbidity and TSS (`docs/field_sheet.md`).
2. Fill in `data/field/samples_template.csv`, upload it to GEE as a table asset.
3. Set the asset path in `gee/gee_s2_matchup.js`, run it, export the CSV to `data/field/padma_s2_matchups.csv`.
4. Run:
   ```bash
   python scripts/run_pipeline.py --input data/field/padma_s2_matchups.csv
   ```
   Without `--demo`, the loader **refuses synthetic files**, so demo numbers cannot be mixed into real results by accident.

## Methods in brief

- **Imagery:** Sentinel-2 L2A (`COPERNICUS/S2_SR_HARMONIZED`).
- **Masking:** Scene Classification Layer removes cloud, shadow, cirrus, and saturation; MNDWI > 0 keeps water pixels.
- **Match-ups:** closest overpass within +/-2 days, 3 x 3 pixel mean.
- **Predictors:** B2-B8, B11, NDTI, NDCI.
- **Models:** log10 linear regression (B4 + NDTI) and random forest (all predictors).
- **Validation:** leave-one-date-out CV (points from one day never appear in both training and test), with R2, RMSE, MAE, MAPE on the original scale.

Full details in [`docs/METHODS.md`](docs/METHODS.md).

## Example output (synthetic demo, not real data)

The figure below is produced from the labeled synthetic dataset to show what the pipeline outputs. It says nothing about the Padma River.

![Demo validation plot (synthetic data)](docs/figures/DEMO_SYNTHETIC_validation_turb_ntu.png)

## Results

**Real results: pending field campaign.**

| Target | Model | n | n_dates | R2 | RMSE | MAE |
|---|---|---|---|---|---|---|
| Turbidity (NTU) | Linear | TBD | TBD | TBD | TBD | TBD |
| Turbidity (NTU) | Random forest | TBD | TBD | TBD | TBD | TBD |
| TSS (mg/L) | Linear | TBD | TBD | TBD | TBD | TBD |
| TSS (mg/L) | Random forest | TBD | TBD | TBD | TBD | TBD |

Values will be filled in only from real field data.

## Limitations

- Single river reach and single season: a proof of concept, not a transferable algorithm.
- Atmospheric correction over turbid water (Sen2Cor) can add error.
- Sampling-to-overpass time offsets and sub-pixel variability are not modeled.
- Small samples make cross-validated estimates noisy; report uncertainty honestly.

## Roadmap

- [x] Pipeline, tests, and documentation
- [ ] Field campaign (target: 40-60 samples over 8-10+ dates)
- [ ] Real validation results and preprint
- [ ] Compare atmospheric corrections (e.g., ACOLITE)
- [ ] Chlorophyll-a / CDOM retrieval

## Citation

See `CITATION.cff`. A Zenodo DOI will be added upon release.

## License

MIT, see `LICENSE`.

## Author

Md. Nahid Hassan, Department of Geology and Mining, University of Rajshahi. GitHub: [@hassannahid2205](https://github.com/hassannahid2205)
