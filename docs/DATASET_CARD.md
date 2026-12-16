# DATASET CARD — PetFinder.my Historical Adoption Prediction Archive

**Source:** Kaggle (`petfinder-adoption-prediction`, historical export; local archive `C:\Users\mrush\Downloads\petfinder-adoption-prediction`).  
**License:** **Subject to Kaggle Competition Rules** (non-commercial research and competition use only; raw files NOT redistributed in `RescuePulse_AI`).  
**Total Corpus Size:** `163,871` files (`2,480,570,191` bytes / `2.31 GiB` binary / `2.481 GB` decimal).

---

## 1. Splits & Schema Summary

- **Training Table (`train/train.csv`):** `14,993` rows × `24` columns (`5,595` unique `RescuerID`s; target `AdoptionSpeed` in `{0, 1, 2, 3, 4}`).
- **Test Table (`test/test.csv`):** `3,972` rows × `23` columns (`1,518` unique `RescuerID`s; **0 `PetID` overlap** and **0 `RescuerID` overlap** with train).
- **Lookup Tables:** `breed_labels.csv` (`307` breeds: `241` dog, `66` cat), `color_labels.csv` (`7` colors), `state_labels.csv` (`15` Malaysian states/territories) — each stored in 3 byte-identical copies at the root.
- **Unstructured Modalities:** `72,776` JPEGs (`0` corrupted, `26.4%` train `<300px`, only `2` true `>=720px` HD images), `72,776` 2019 Google Vision JSONs, and `18,307` Google Cloud NLP JSONs (`539` non-empty train texts missing sentiment JSON; `0` Malay tags).

## 2. Known Biases & Missingness

- **Geographic Concentration:** `Selangor` (`58.12%`) + `Kuala Lumpur` (`25.65%`) = `83.77%` of training records. `Perlis` (`n=3`) appears solely in `test.csv`.
- **Sentinel Codes:** `~12.1%–12.5%` of `Vaccinated`, `Dewormed`, and `Sterilized` contain `3 = Not Sure`. `84.46%` of listings have `Fee = 0` MYR.
- **No Fundraising Ground Truth:** Contains **zero** donations, donor sessions, sponsor contracts, shelter costs, or fraud labels.
- **Demonstration Data Policy:** Because raw Kaggle photos and texts cannot be redistributed under MIT/Apache 2.0, the `RescuePulse_AI` live demo seeds anonymized/synthetic demonstration animals with original project-created assets.
