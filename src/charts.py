"""Plotly figure builders (all share one look)."""
from __future__ import annotations

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from .data import FEATURE_LABELS, iqr_bounds
from .style import BLUE, GREEN, MUTED, NAVY, ORANGE, PURPLE

FONT = dict(family="Inter, Segoe UI, sans-serif", color="#41506f", size=12)
GRID = "#e8eef9"


def _base(fig: go.Figure, height: int = 300, legend_bottom: bool = False) -> go.Figure:
    fig.update_layout(
        height=height,
        margin=dict(l=8, r=8, t=10, b=8),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=FONT,
        legend=dict(orientation="h", yanchor="top", y=-0.18, xanchor="center", x=0.5)
        if legend_bottom else dict(orientation="h", yanchor="bottom", y=1.0, xanchor="center", x=0.5),
        hoverlabel=dict(font_family="Inter, sans-serif"),
    )
    fig.update_xaxes(showgrid=False, linecolor=GRID, zeroline=False)
    fig.update_yaxes(gridcolor=GRID, zeroline=False)
    return fig


# ---------------------------------------------------------------- dashboard
PRICE_BINS = [0, 50_000, 75_000, 100_000, 125_000, np.inf]
PRICE_LABELS = ["< $50K", "$50–75K", "$75–100K", "$100–125K", "$125K+"]


def price_distribution(df: pd.DataFrame, height: int = 300) -> go.Figure:
    bucket = pd.cut(df["price"], PRICE_BINS, labels=PRICE_LABELS, right=False)
    counts = bucket.value_counts().reindex(PRICE_LABELS).fillna(0)
    fig = go.Figure(go.Bar(
        x=PRICE_LABELS, y=counts.values, marker=dict(color=BLUE),
        hovertemplate="%{x}: %{y} houses<extra></extra>",
    ))
    fig.update_layout(xaxis_title="Price range", yaxis_title="Count", bargap=0.18)
    return _base(fig, height)


def neighbourhood_donut(df: pd.DataFrame, height: int = 300) -> go.Figure:
    grp = df.groupby("prefer")["price"].agg(["count", "mean"])
    labels, values, hover = [], [], []
    for key, name in (("yes", "Preferred area"), ("no", "Standard area")):
        if key in grp.index:
            labels.append(name)
            values.append(int(grp.loc[key, "count"]))
            hover.append(f"avg ${grp.loc[key, 'mean']:,.0f}")
    fig = go.Figure(go.Pie(
        labels=labels, values=values, hole=0.62, sort=False, customdata=hover,
        marker=dict(colors=[ORANGE, BLUE], line=dict(color="#fff", width=2)),
        textinfo="percent", textfont=dict(size=13, color="#fff"),
        hovertemplate="%{label}<br>%{value} houses (%{percent})<br>%{customdata}<extra></extra>",
    ))
    return _base(fig, height, legend_bottom=True)


def model_performance(metrics: pd.DataFrame, height: int = 300) -> go.Figure:
    """Left panel: RMSE & MAE in $K. Right panel: R²."""
    fig = make_subplots(rows=1, cols=2, column_widths=[0.62, 0.38], horizontal_spacing=0.14,
                        subplot_titles=("Error ($K)", "R²"))
    names = list(metrics.index)
    short = {"Linear Regression": "Linear", "Random Forest": "Forest", "Gradient Boosting": "Boosting"}
    x = [short.get(n, n) for n in names]
    fig.add_bar(x=x, y=(metrics["RMSE"] / 1000).round(2), name="RMSE", marker_color=BLUE, row=1, col=1)
    fig.add_bar(x=x, y=(metrics["MAE"] / 1000).round(2), name="MAE", marker_color=GREEN, row=1, col=1)
    fig.add_bar(x=x, y=metrics["R2"].round(3), name="R²", marker_color=PURPLE, row=1, col=2, showlegend=True)
    fig.update_layout(barmode="group", bargap=0.25)
    fig.update_yaxes(range=[0, 1], row=1, col=2)
    fig.update_annotations(font=dict(size=12, color=MUTED))
    return _base(fig, height)


# ---------------------------------------------------------------- data analysis
def price_vs_log(df: pd.DataFrame, height: int = 320) -> go.Figure:
    fig = make_subplots(rows=1, cols=2, subplot_titles=("Price", "log(Price)"))
    fig.add_histogram(x=df["price"], marker_color=BLUE, nbinsx=30, showlegend=False, row=1, col=1)
    fig.add_histogram(x=np.log(df["price"]), marker_color=GREEN, nbinsx=30, showlegend=False, row=1, col=2)
    fig.update_annotations(font=dict(size=12, color=MUTED))
    return _base(fig, height)


def price_boxplot(df: pd.DataFrame, height: int = 320) -> go.Figure:
    fig = go.Figure(go.Box(y=df["price"], marker_color=BLUE, boxpoints="outliers", name="price",
                           line=dict(color=BLUE), fillcolor="rgba(47,109,246,.18)"))
    lo, hi = iqr_bounds(df["price"])
    fig.add_hline(y=hi, line_dash="dot", line_color=ORANGE,
                  annotation_text=f"IQR upper bound ${hi:,.0f}", annotation_position="top left")
    fig.update_layout(yaxis_title="Price ($)", showlegend=False)
    return _base(fig, height)


def price_vs_feature(df: pd.DataFrame, feature: str, height: int = 320) -> go.Figure:
    color = {"bedrooms": "#ef4444", "garage": "#16a34a", "bathrooms": PURPLE}.get(feature, BLUE)
    rng = np.random.default_rng(42)
    jitter = rng.normal(0, 0.06, len(df))  # small horizontal jitter so points do not overlap
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=df[feature] + jitter, y=df["price"], mode="markers", name="houses",
                             marker=dict(color=color, opacity=0.5, size=7),
                             hovertemplate="$%{y:,.0f}<extra></extra>"))
    means = df.groupby(feature)["price"].mean().reset_index()
    fig.add_trace(go.Scatter(x=means[feature], y=means["price"], mode="lines+markers", name="average",
                             line=dict(color=NAVY, width=2), marker=dict(size=8),
                             hovertemplate="average $%{y:,.0f}<extra></extra>"))
    fig.update_layout(xaxis_title=FEATURE_LABELS.get(feature, feature), yaxis_title="Price ($)", showlegend=False)
    fig.update_xaxes(dtick=1)
    return _base(fig, height)


def lotsize_vs_price(df: pd.DataFrame, height: int = 320) -> go.Figure:
    fig = px.scatter(df, x="lotsize", y="price", opacity=0.6, color_discrete_sequence=[BLUE],
                     trendline="ols" if _has_statsmodels() else None)
    fig.update_layout(xaxis_title="Lot size (sq ft)", yaxis_title="Price ($)", showlegend=False)
    return _base(fig, height)


def _has_statsmodels() -> bool:
    try:
        import statsmodels  # noqa: F401
        return True
    except Exception:
        return False


def correlation_heatmap(df_enc: pd.DataFrame, height: int = 420) -> go.Figure:
    corr = df_enc.corr(numeric_only=True).round(2)
    labels = [FEATURE_LABELS.get(c, c.title()) for c in corr.columns]
    fig = go.Figure(go.Heatmap(
        z=corr.values, x=labels, y=labels, zmin=-1, zmax=1, colorscale="RdBu_r", reversescale=False,
        text=corr.values, texttemplate="%{text}", textfont=dict(size=10),
        hovertemplate="%{y} vs %{x}: %{z}<extra></extra>",
    ))
    fig.update_yaxes(autorange="reversed")
    fig.update_xaxes(tickangle=-40)
    return _base(fig, height)


def average_by_feature(df_enc: pd.DataFrame, feature: str, height: int = 300) -> go.Figure:
    grp = df_enc.groupby(feature)["price"].mean().reset_index()
    grp[feature] = grp[feature].astype(str)
    fig = go.Figure(go.Bar(x=grp[feature], y=grp["price"], marker=dict(color=GREEN),
                           hovertemplate="%{x}: $%{y:,.0f}<extra></extra>"))
    fig.update_layout(xaxis_title=FEATURE_LABELS.get(feature, feature), yaxis_title="Average price ($)")
    return _base(fig, height)


# ---------------------------------------------------------------- model performance
def actual_vs_predicted(test: pd.DataFrame, model: str, height: int = 360) -> go.Figure:
    lo = float(min(test["actual"].min(), test[model].min()))
    hi = float(max(test["actual"].max(), test[model].max()))
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=test["actual"], y=test[model], mode="markers", name="Test houses",
                             marker=dict(color=BLUE, size=8, opacity=0.65)))
    fig.add_trace(go.Scatter(x=[lo, hi], y=[lo, hi], mode="lines", name="Perfect prediction",
                             line=dict(color=ORANGE, dash="dash")))
    fig.update_layout(xaxis_title="Actual price ($)", yaxis_title="Predicted price ($)")
    return _base(fig, height, legend_bottom=True)


def residuals(test: pd.DataFrame, model: str, height: int = 360) -> go.Figure:
    res = test["actual"] - test[model]
    fig = go.Figure(go.Histogram(x=res, nbinsx=25, marker_color=PURPLE))
    fig.add_vline(x=0, line_dash="dash", line_color=ORANGE)
    fig.update_layout(xaxis_title="Residual (actual − predicted, $)", yaxis_title="Count", showlegend=False)
    return _base(fig, height)


def importance_bar(importance: pd.DataFrame, height: int = 360) -> go.Figure:
    imp = importance.sort_values("importance")
    labels = [FEATURE_LABELS.get(f, f) for f in imp["feature"]]
    fig = go.Figure(go.Bar(x=imp["importance"], y=labels, orientation="h",
                           marker=dict(color=BLUE),
                           hovertemplate="%{y}: %{x:.1%}<extra></extra>"))
    fig.update_layout(xaxis_title="Importance (Random Forest)", xaxis_tickformat=".0%")
    return _base(fig, height)


def coef_bar(coefs: pd.DataFrame, height: int = 360) -> go.Figure:
    c = coefs[~coefs["feature"].isin(["lotsize"])].sort_values("pct_effect")
    labels = [FEATURE_LABELS.get(f, f) for f in c["feature"]]
    colors = [GREEN if v >= 0 else "#ef4444" for v in c["pct_effect"]]
    fig = go.Figure(go.Bar(x=c["pct_effect"], y=labels, orientation="h", marker_color=colors,
                           hovertemplate="%{y}: %{x:+.1f}%<extra></extra>"))
    fig.update_layout(xaxis_title="Change in price per +1 unit / if 'yes' (%)")
    return _base(fig, height)
