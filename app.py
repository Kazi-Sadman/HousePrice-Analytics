"""HousePrice AI - Streamlit dashboard.  Run:  streamlit run app.py"""
import streamlit as st

st.set_page_config(page_title="HousePrice AI", page_icon="🏠", layout="wide")

from src import views  # noqa: E402
from src.components import wide_kwargs  # noqa: E402
from src.data import load_encoded, load_raw  # noqa: E402
from src.modeling import load_or_train  # noqa: E402
from src.style import build_css  # noqa: E402

st.markdown(build_css(), unsafe_allow_html=True)


@st.cache_data(show_spinner=False)
def get_data():
    return load_raw(), load_encoded()


@st.cache_resource(show_spinner="Training models…")
def get_bundle():
    return load_or_train()


df, df_enc = get_data()
bundle = get_bundle()

PAGES = {
    "🏠  Dashboard": views.dashboard,
    "📊  Data Analysis": views.data_analysis,
    "🎯  Model Performance": views.model_performance,
    "🧮  Price Prediction": views.price_prediction,
    "🗄️  Dataset Explorer": views.dataset_explorer,
    "ℹ️  About": views.about,
}

if "page" not in st.session_state:
    st.session_state.page = list(PAGES)[0]

with st.sidebar:
    st.markdown(
        """<div class="brand"><div class="logo">🏠</div><div class="name">HousePrice AI</div>
        <div class="tag">House Price Analysis<br>&amp; Prediction</div></div>""",
        unsafe_allow_html=True,
    )

    for name in PAGES:
        is_active = st.session_state.page == name
        if st.button(
            name,
            key=f"nav_{name}",
            type="primary" if is_active else "secondary",
            **wide_kwargs(st.button),
        ):
            st.session_state.page = name
            st.rerun()

    st.markdown('<div class="side-house"></div>', unsafe_allow_html=True)
    st.markdown('<div class="side-tag">Smarter Insights.<br>Better Decisions.</div>', unsafe_allow_html=True)

PAGES[st.session_state.page](df, df_enc, bundle)
