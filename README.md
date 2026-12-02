# HousePrice AI — House Price Analysis & Prediction (R + Streamlit)

[![Live Demo](https://img.shields.io/badge/Live%20Demo-Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)](https://houseprice-analytics-tcjb5avrfmh6bkkgexiju4.streamlit.app/)

A complete house price project:

- **R** — data preparation, cleaning, analysis and model evaluation (`r/house_price_prediction.R`)
- **Streamlit** — an interactive dashboard (Dashboard, Data Analysis, Model Performance, Price Prediction,
  Dataset Explorer, About) that compares Linear Regression, Random Forest and Gradient Boosting and predicts
  the price of a property.

🔗 **Live App:** [houseprice-analytics.streamlit.app](https://houseprice-analytics-tcjb5avrfmh6bkkgexiju4.streamlit.app/)

![HousePrice AI Dashboard](assets/dashboard_overview.png)

<!-- Replace `assets/dashboard_overview.png` with the actual path where you save your screenshot in your repo -->

## Quick start (dashboard)

```bash
pip install -r requirements.txt
python train_model.py        # optional: re-trains the models and refreshes artifacts/
streamlit run app.py
```
