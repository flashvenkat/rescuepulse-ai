# Contributing to RescuePulse AI

Thank you for contributing to open-source animal welfare fundraising tools!

## License & Attribution
- All source code contributions are licensed under the **MIT License** (`LICENSE`).
- Research reports, model cards, and dataset documentation remain licensed under **CC BY 4.0**.

## Mandatory Rules for Contributors
1. **No Raw Competition Data:** Never commit raw Kaggle PetFinder.my CSVs, images, descriptions, or PII into Git history. Use `ml/train_pipeline.py` locally against your competition copy.
2. **Epistemic Integrity:** Do not claim prolonged-stay probability predicts donation conversion, medical severity, or intrinsic animal worth. Keep all financial/conversion hypotheses separated from measured latency/accuracy metrics.
3. **Simulation Safeguards:** Never bypass `ALLOW_REAL_PAYMENTS=false` or `Idempotency-Key` checks in pull requests without an explicit charity KYC & payment gateway audit.
4. **Testing:** Run `pytest tests/ -v` and `cd frontend && npm test && npm run build` prior to opening a PR.
