"""Reusable Streamlit UI pieces (cards, KPIs, hero, prediction inputs)."""
from __future__ import annotations

import inspect

import streamlit as st

AMENITIES = {
    "driveway": "Driveway",
    "recreation": "Recreation room",
    "fullbase": "Full basement",
    "gasheat": "Gas heating",
    "aircon": "Air conditioning",
}


# ------------------------------------------------------------------ version-safe helpers
def _stretch(fn) -> dict:
    """Streamlit >=1.50 uses width='stretch'; older versions use use_container_width."""
    try:
        params = inspect.signature(fn).parameters
    except (TypeError, ValueError):
        return {"use_container_width": True}
    if "width" in params:
        return {"width": "stretch"}
    return {"use_container_width": True}


def show_chart(fig) -> None:
    st.plotly_chart(fig, config={"displayModeBar": False}, **_stretch(st.plotly_chart))


def show_table(df, **kwargs) -> None:
    st.dataframe(df, hide_index=True, **_stretch(st.dataframe), **kwargs)


def wide_kwargs(fn) -> dict:
    return _stretch(fn)


# ------------------------------------------------------------------ static blocks
def hero(title: str, subtitle: str, icon: str = "🏠") -> None:
    st.markdown(
        f"""
        <div class="hero">
          <div class="ico">{icon}</div>
          <div><h1>{title}</h1><p>{subtitle}</p></div>
          <span class="badge">R + Streamlit &nbsp;●</span>
        </div>
        """,
        unsafe_allow_html=True,
    )


def kpi(icon: str, label: str, value: str, color: str) -> None:
    st.markdown(
        f"""<div class="kpi {color}"><div class="icon">{icon}</div>
        <div><div class="label">{label}</div><div class="value">{value}</div></div></div>""",
        unsafe_allow_html=True,
    )


def card_title(icon: str, title: str, sub: str | None = None) -> None:
    html = f'<div class="card-title"><span>{icon}</span><span>{title}</span></div>'
    if sub:
        html += f'<div class="card-sub">{sub}</div>'
    st.markdown(html, unsafe_allow_html=True)


def page_title(text: str) -> None:
    st.markdown(f'<h2 class="page-title">{text}</h2>', unsafe_allow_html=True)


def insight(text: str) -> None:
    st.markdown(f'<div class="insight"><span class="dot">✓</span><span>{text}</span></div>', unsafe_allow_html=True)


def result_box(price: float, low: float, high: float, model: str) -> None:
    st.markdown(
        f"""
        <div class="result">
          <div class="tick">✓</div>
          <div class="cap">Predicted Price</div>
          <div class="big">${price:,.0f}</div>
          <div class="small">(≈ ${price/1000:,.0f}K)</div>
          <div class="small" style="margin-top:8px">Likely range ${low/1000:,.0f}K – ${high/1000:,.0f}K</div>
          <div class="small">Model: {model}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


# ------------------------------------------------------------------ property inputs
def property_inputs(prefix: str) -> dict:
    """Render the property widgets and return a feature dict for the model."""
    c1 = st.columns(3)
    lot = c1[0].number_input("Lot size (sq ft)", 1500, 17000, 5000, step=100, key=f"{prefix}_lot")
    beds = c1[1].selectbox("Bedrooms", [1, 2, 3, 4, 5, 6], index=2, key=f"{prefix}_beds")
    baths = c1[2].selectbox("Bathrooms", [1, 2, 3, 4], index=0, key=f"{prefix}_baths")

    c2 = st.columns(3)
    stories = c2[0].selectbox("Stories", [1, 2, 3, 4], index=1, key=f"{prefix}_stories")
    garage = c2[1].selectbox("Garage spaces", [0, 1, 2, 3], index=1, key=f"{prefix}_garage")
    hood = c2[2].selectbox("Neighbourhood", ["Standard", "Preferred"], index=0, key=f"{prefix}_hood")

    chosen = st.multiselect(
        "Features", list(AMENITIES.values()), default=["Driveway"], key=f"{prefix}_amen",
    )
    inputs = {
        "lotsize": lot, "bedrooms": beds, "bathrooms": baths, "stories": stories,
        "garage": garage, "prefer": int(hood == "Preferred"),
    }
    for key, label in AMENITIES.items():
        inputs[key] = int(label in chosen)
    return inputs
