# HousePrice AI — House Price Analysis & Prediction (R + Streamlit)

A complete house price project:

* **R** — data preparation, cleaning, analysis and model evaluation (`r/house_price_prediction.R`)
* **Streamlit** — an interactive dashboard (Dashboard, Data Analysis, Model Performance, Price Prediction,
  Dataset Explorer, About) that compares Linear Regression, Random Forest and Gradient Boosting and predicts
  the price of a property.

## Quick start (dashboard)

```bash
pip install -r requirements.txt
python train_model.py        # optional: re-trains the models and refreshes artifacts/
streamlit run app.py
```

Windows: double-click `run_app.bat`. Mac/Linux: `./run_app.sh`.

If `artifacts/model_bundle.joblib` is missing or was saved with another scikit-learn version, the app
retrains the models automatically (takes a few seconds).

## Run the R analysis

Open `r/house_price_prediction.R` in RStudio and run it (needs the `MASS` package). It reads
`data/HousePrices.csv` and writes to `outputs/`:

| File | Content |
|---|---|
| `cleaned_house_prices.csv`, `normalized_house_prices.csv` | cleaned data / min-max normalised lotsize |
| `train_data.csv`, `test_data.csv` | 80/20 split (seed 42) |
| `model_metrics_r.csv` | RMSE, MAE, R² of the R models on the test set |
| `05_…png` – `13_…png` | plots (log transform, boxplot, scatter plots, actual vs predicted …) |
| `../df_log.csv`, `df_log.csv` | processed data with `price_log` |

What was added to the original script: the unused `dev.off()` that stops a fresh run was removed, every plot is
saved as a PNG, the cleaned / normalised / train / test CSVs promised by the old README are now written, and a
model-evaluation step (Step 10) was added: full linear model, stepwise model and a stepwise `log(price)` model,
scored with RMSE, MAE and R² on the test set, plus a prediction for an example house.

## Project structure

```
HousePrice-AI/
├── app.py                  Streamlit entry point
├── train_model.py          trains + saves the models
├── src/                    data, modeling, charts, components, views, style
├── assets/                 banner and sidebar images
├── data/                   HousePrices.csv, df_log.csv
├── r/house_price_prediction.R
├── outputs/                R outputs and plots
├── artifacts/              saved model + metrics.json
├── .streamlit/config.toml
└── requirements.txt
```

## Results (546 houses, 80/20 split, models trained on log(price))

| Model | RMSE | MAE | R² |
|---|---|---|---|
| Linear Regression | $15,475 | $10,750 | 0.642 |
| Random Forest | $16,480 | $12,041 | 0.593 |
| Gradient Boosting | $15,566 | $11,623 | 0.637 |

The numbers on the dashboard are computed from your data, so they differ from the example values in the
design mock-up (which showed 5,000 houses and R² = 0.89).

## Notes

* The dataset has no location or property-age column, so the design's "Location" became **Neighbourhood**
  (the `prefer` column) and "Property Age" was dropped. Prediction inputs: lot size, bedrooms, bathrooms,
  stories, garage spaces, neighbourhood and five yes/no features.
* The Python models train on the original `HousePrices.csv`. The R pipeline deliberately injects missing values
  and noise into the data to practise cleaning them, so it works on a slightly altered copy.

## Authors

Tanvir Rahman and Kazi Sadman — Computer Science and Engineering
