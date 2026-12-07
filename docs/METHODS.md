# Methods

## 1. Study design
Paired in situ and satellite observations are collected along a reach of the Padma River at Rajshahi during the dry season (Nov-Mar), when cloud-free overpasses are most frequent.

## 2. In situ measurements
- **Turbidity (NTU):** turbidimeter reading of a well-mixed surface sample; calibration standards recorded.
- **TSS (mg/L):** gravimetric. A known volume is filtered through a pre-weighed dried filter; the filter is dried again and re-weighed. TSS = mass difference / volume.
- **Auxiliary:** temperature, pH, EC, Secchi depth, GPS, time.
- **QC:** field duplicates at about 1 in 5 stations; blanks as available.

## 3. Satellite data
Sentinel-2 Level-2A surface reflectance via Google Earth Engine. Pixels flagged by the Scene Classification Layer as cloud, shadow, cirrus, saturated, or defective are masked. Water pixels are kept where MNDWI = (B3 - B11)/(B3 + B11) > 0.

For each sample, the overpass closest in time within +/-2 days is chosen, and the mean of a 3 x 3 pixel window (30 m buffer) is extracted.

## 4. Predictors
Bands B2, B3, B4, B5, B6, B8, B11 (reflectance, 0-1) and:
- NDTI = (B4 - B3)/(B4 + B3)
- NDCI = (B5 - B4)/(B5 + B4)

## 5. Models
Targets are log10-transformed (positive, right-skewed).
1. Linear regression on B4 and NDTI (parsimonious, physically motivated).
2. Random forest (300 trees, min leaf 2) on all predictors.

## 6. Validation
Leave-one-date-out cross-validation: all samples from one date are held out together, and the model is trained on the remaining dates. This avoids leakage from shared atmospheric and river conditions that random k-fold would allow. Predictions are back-transformed and scored with R2, RMSE, MAE, and MAPE on the original scale. At least three distinct dates are required.

## 7. Synthetic data policy
The synthetic file exists only to test code. It is flagged `is_synthetic`, labeled in its filename, and blocked from real runs. No metric derived from it may be reported as a result.

## 8. Known limitations
See the README. Report cross-validated metrics as they are, including poor ones.
