"""The six pages of the dashboard."""
from __future__ import annotations

import numpy as np
import pandas as pd
import streamlit as st

from . import charts
from .components import (
    card_title, hero, insight, kpi, page_title, property_inputs, result_box,
    show_chart, show_table, wide_kwargs,
)
from .data import BINARY_COLS, FEATURE_LABELS, iqr_bounds, money, skewness
from .modeling import predict_price

SUBTITLE = "Explore, Analyze and Predict House Prices"


# ====================================================================== helpers
def _best_scores(bundle: dict) -> tuple[str, float, float, float]:
    best = bundle["best"]
    m = bundle["metrics"].loc[best]
    return best, float(m["R2"]), float(m["MAE"]), float(m["RMSE"])


def _predict_block(prefix: str, bundle: dict, df_enc: pd.DataFrame, expanded: bool) -> None:
    """Inputs + button on the left, green result box on the right."""
    state_key = f"{prefix}_result"
    left, right = st.columns([2.6, 1], gap="medium")
    with left:
        with st.form(f"{prefix}_form"):
            inputs = property_inputs(prefix)
            model_name = bundle["best"]
            if expanded:
                model_name = st.selectbox("Model", list(bundle["models"]), index=list(bundle["models"]).index(bundle["best"]),
                                          key=f"{prefix}_model")
            go = st.form_submit_button("✨  Predict Price", **wide_kwargs(st.form_submit_button))
        if go or state_key not in st.session_state:
            st.session_state[state_key] = (predict_price(bundle, inputs, model_name), inputs)
    with right:
        res, _ = st.session_state[state_key]
        result_box(res["price"], res["low"], res["high"], res["model"])


# ====================================================================== dashboard
def dashboard(df: pd.DataFrame, df_enc: pd.DataFrame, bundle: dict) -> None:
    hero("HousePrice AI", SUBTITLE)
    best, r2, mae, _ = _best_scores(bundle)

    k = st.columns(4, gap="medium")
    with k[0]:
        kpi("🏠", "Average Price", money(df["price"].mean()), "blue")
    with k[1]:
        kpi("🗄️", "Dataset Size", f"{len(df):,}", "green")
    with k[2]:
        kpi("📈", "Model R²", f"{r2:.2f}", "purple")
    with k[3]:
        kpi("🎯", "Mean Error", money(mae), "orange")

    st.write("")
    c1, c2, c3 = st.columns([1.45, 1, 1.25], gap="medium")
    with c1, st.container(border=True):
        card_title("📊", "House Price Distribution")
        show_chart(charts.price_distribution(df))
    with c2, st.container(border=True):
        card_title("🥧", "Price by Neighbourhood")
        show_chart(charts.neighbourhood_donut(df))
    with c3, st.container(border=True):
        card_title("🏆", "Model Performance")
        show_chart(charts.model_performance(bundle["metrics"]))

    st.write("")
    p1, p2 = st.columns([2.2, 1], gap="medium")
    with p1, st.container(border=True):
        card_title("🧮", "Predict House Price", "Enter property details to get an estimated price.")
        _predict_block("dash", bundle, df_enc, expanded=False)
    with p2, st.container(border=True):
        card_title("💡", "Key Insights")
        q1, q3 = df["price"].quantile(0.25), df["price"].quantile(0.75)
        pref = df_enc.groupby("prefer")["price"].mean()
        ac = df_enc.groupby("aircon")["price"].mean()
        insight(f"Most houses are priced between <b>{money(q1)} – {money(q3)}</b>.")
        insight(f"Preferred neighbourhoods sell for <b>{(pref[1] / pref[0] - 1) * 100:.0f}% more</b> on average.")
        insight(f"Air-conditioned homes sell for <b>{(ac[1] / ac[0] - 1) * 100:.0f}% more</b> on average.")
        insight(f"<b>{best}</b> achieved the best performance (R² = {r2:.2f}).")


# ====================================================================== data analysis
def data_analysis(df: pd.DataFrame, df_enc: pd.DataFrame, bundle: dict) -> None:
    hero("Data Analysis", "Distributions, outliers, relationships and correlations")
    lo, hi = iqr_bounds(df["price"])
    n_out = int(((df["price"] < lo) | (df["price"] > hi)).sum())
    k = st.columns(4, gap="medium")
    with k[0]:
        kpi("💵", "Median Price", money(df["price"].median()), "blue")
    with k[1]:
        kpi("📐", "Skewness (price)", f"{skewness(df['price']):.2f}", "green")
    with k[2]:
        kpi("📉", "Skewness (log price)", f"{skewness(np.log(df['price'])):.2f}", "purple")
    with k[3]:
        kpi("🚩", "Price Outliers (IQR)", f"{n_out}", "orange")
    st.write("")

    t1, t2, t3, t4 = st.tabs(["Distribution", "Relationships", "Correlation", "Summary statistics"])
    with t1:
        a, b = st.columns(2, gap="medium")
        with a, st.container(border=True):
            card_title("📊", "Price before and after log transform",
                       "The log transform reduces the right skew, which helps linear models.")
            show_chart(charts.price_vs_log(df))
        with b, st.container(border=True):
            card_title("📦", "Price boxplot (IQR method)",
                       f"Upper bound ${hi:,.0f}; {n_out} houses lie above it.")
            show_chart(charts.price_boxplot(df))
    with t2:
        a, b = st.columns(2, gap="medium")
        with a, st.container(border=True):
            feat = st.selectbox("Compare price with", ["bedrooms", "bathrooms", "stories", "garage"],
                                format_func=lambda f: FEATURE_LABELS[f])
            show_chart(charts.price_vs_feature(df, feat))
        with b, st.container(border=True):
            card_title("📏", "Lot size vs price")
            show_chart(charts.lotsize_vs_price(df))
        with st.container(border=True):
            amen = st.selectbox("Average price by feature", BINARY_COLS, format_func=lambda f: FEATURE_LABELS[f])
            show_chart(charts.average_by_feature(df_enc, amen))
    with t3:
        with st.container(border=True):
            card_title("🔗", "Correlation matrix", "Positive values (red) move together with price; negative (blue) move opposite.")
            show_chart(charts.correlation_heatmap(df_enc))
    with t4:
        with st.container(border=True):
            card_title("🧾", "Descriptive statistics")
            desc = df_enc.describe().T.round(2).reset_index().rename(columns={"index": "feature"})
            show_table(desc)


# ====================================================================== model performance
def model_performance(df: pd.DataFrame, df_enc: pd.DataFrame, bundle: dict) -> None:
    hero("Model Performance", "Linear Regression vs Random Forest vs Gradient Boosting")
    best, r2, mae, rmse = _best_scores(bundle)
    k = st.columns(4, gap="medium")
    with k[0]:
        kpi("🏆", "Best Model", best, "blue")
    with k[1]:
        kpi("📈", "R² (test)", f"{r2:.2f}", "purple")
    with k[2]:
        kpi("📏", "RMSE", money(rmse), "green")
    with k[3]:
        kpi("🎯", "MAE", money(mae), "orange")
    st.write("")

    a, b = st.columns([1.2, 1], gap="medium")
    with a, st.container(border=True):
        card_title("🏆", "Model comparison",
                   f"Trained on {bundle['n_train']} houses, tested on {bundle['n_test']} (80/20 split, seed 42).")
        show_chart(charts.model_performance(bundle["metrics"], height=320))
    with b, st.container(border=True):
        card_title("🧾", "Scores")
        tbl = bundle["metrics"].reset_index()
        tbl["RMSE"] = tbl["RMSE"].map(lambda v: f"${v:,.0f}")
        tbl["MAE"] = tbl["MAE"].map(lambda v: f"${v:,.0f}")
        tbl["R2"] = tbl["R2"].map(lambda v: f"{v:.3f}")
        show_table(tbl.rename(columns={"R2": "R²"}))
        st.caption("Models predict log(price); errors are measured in dollars on the held-out test set.")

    st.write("")
    with st.container(border=True):
        model = st.selectbox("Inspect model", list(bundle["models"]), index=list(bundle["models"]).index(best))
        c1, c2 = st.columns(2, gap="medium")
        with c1:
            card_title("🎯", "Actual vs predicted")
            show_chart(charts.actual_vs_predicted(bundle["test_results"], model))
        with c2:
            card_title("📉", "Residuals")
            show_chart(charts.residuals(bundle["test_results"], model))

    st.write("")
    i1, i2 = st.columns(2, gap="medium")
    with i1, st.container(border=True):
        card_title("🌲", "What drives the price? (Random Forest)")
        show_chart(charts.importance_bar(bundle["importance"]))
    with i2, st.container(border=True):
        card_title("➗", "Linear model effects", "Approximate % price change for +1 unit (or 'yes').")
        show_chart(charts.coef_bar(bundle["coefs"]))


# ====================================================================== price prediction
def price_prediction(df: pd.DataFrame, df_enc: pd.DataFrame, bundle: dict) -> None:
    hero("Price Prediction", "Describe a property and get an estimated price")
    with st.container(border=True):
        card_title("🧮", "Property details")
        _predict_block("pred", bundle, df_enc, expanded=True)

    res, inputs = st.session_state["pred_result"]
    st.write("")
    a, b = st.columns([1.3, 1], gap="medium")
    with a, st.container(border=True):
        card_title("⚖️", "All models, same property")
        rows = []
        for name in bundle["models"]:
            r = predict_price(bundle, inputs, name)
            rows.append({"Model": name, "Predicted price": r["price"]})
        cmp = pd.DataFrame(rows)
        import plotly.graph_objects as go
        fig = go.Figure(go.Bar(x=cmp["Model"], y=cmp["Predicted price"],
                               marker=dict(color=["#2f6df6", "#22b573", "#8b5cf6"]),
                               text=[f"${v:,.0f}" for v in cmp["Predicted price"]], textposition="outside"))
        fig.update_layout(yaxis_title="Predicted price ($)")
        show_chart(charts._base(fig, 300))
    with b, st.container(border=True):
        card_title("🏘️", "Similar houses in the data")
        sim = df_enc[(df_enc["bedrooms"] == inputs["bedrooms"]) & (df_enc["bathrooms"] == inputs["bathrooms"])]
        if len(sim):
            insight(f"<b>{len(sim)}</b> houses have {inputs['bedrooms']} bedrooms and {inputs['bathrooms']} bathrooms.")
            insight(f"Their average price is <b>${sim['price'].mean():,.0f}</b> (median ${sim['price'].median():,.0f}).")
            insight(f"Range: <b>${sim['price'].min():,.0f} – ${sim['price'].max():,.0f}</b>.")
        else:
            insight("No houses in the data share this bedroom and bathroom combination.")
        st.caption("The 'likely range' is the predicted price ± the model's test RMSE. It is an estimate, not a valuation.")


# ====================================================================== dataset explorer
def dataset_explorer(df: pd.DataFrame, df_enc: pd.DataFrame, bundle: dict) -> None:
    hero("Dataset Explorer", "Filter, browse and download the house prices dataset")
    with st.container(border=True):
        c = st.columns(4, gap="medium")
        pmin, pmax = int(df["price"].min()), int(df["price"].max())
        price_rng = c[0].slider("Price range ($)", pmin, pmax, (pmin, pmax), step=1000)
        beds = c[1].multiselect("Bedrooms", sorted(df["bedrooms"].unique()))
        hood = c[2].selectbox("Neighbourhood", ["All", "Preferred", "Standard"])
        ac = c[3].selectbox("Air conditioning", ["All", "Yes", "No"])

    out = df[(df["price"] >= price_rng[0]) & (df["price"] <= price_rng[1])]
    if beds:
        out = out[out["bedrooms"].isin(beds)]
    if hood != "All":
        out = out[out["prefer"] == ("yes" if hood == "Preferred" else "no")]
    if ac != "All":
        out = out[out["aircon"] == ac.lower()]

    st.write("")
    with st.container(border=True):
        top = st.columns([3, 1])
        top[0].markdown(f"<span class='pill'>{len(out):,} of {len(df):,} houses</span>"
                        f"<span class='pill'>avg {money(out['price'].mean()) if len(out) else '–'}</span>",
                        unsafe_allow_html=True)
        top[1].download_button("⬇️ Download CSV", out.to_csv(index=False).encode(), "filtered_house_prices.csv",
                               "text/csv", **wide_kwargs(st.download_button))
        show_table(out, column_config={"price": st.column_config.NumberColumn("price", format="$%d")})


# ====================================================================== about
def about(df: pd.DataFrame, df_enc: pd.DataFrame, bundle: dict) -> None:
    hero("About", "House Price Data Preparation, Analysis and Prediction")
    a, b = st.columns([1.3, 1], gap="medium")
    with a, st.container(border=True):
        card_title("📘", "The project")
        st.markdown(
            """
HousePrice AI turns a University R data-preparation project into a complete prediction workflow.

**R part** (`r/house_price_prediction.R`): loading, missing-value handling (row deletion, mean and mode
imputation), noise detection and cleaning, min-max normalisation, yes/no → 1/0 encoding, log transform of
price, IQR outlier detection, descriptive statistics, plots, an 80/20 train/test split, stepwise regression
(`stepAIC`) and model evaluation (RMSE, MAE, R²).

**Streamlit part** (this app): an interactive dashboard that compares Linear Regression, Random Forest and
Gradient Boosting and predicts the price of a property from its details.
            """
        )
        card_title("🗂️", "Dataset")
        st.markdown(
            f"{len(df)} house sales with 11 features: lot size, bedrooms, bathrooms, stories, garage spaces and "
            "six yes/no features (driveway, recreation room, full basement, gas heating, air conditioning, "
            "preferred neighbourhood)."
        )
    with b, st.container(border=True):
        card_title("🛠️", "Built with")
        st.markdown("- R, RStudio, MASS\n- Python, scikit-learn, pandas\n- Streamlit, Plotly")
        card_title("👥", "Authors")
        st.markdown("Tanvir Rahman and Kazi Sadman  \nComputer Science and Engineering")
        card_title("⚠️", "Please note")
        st.caption("Predictions are statistical estimates learned from this one dataset. They are not real valuations.")
