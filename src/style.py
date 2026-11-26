"""Global CSS that turns Streamlit into the HousePrice AI dashboard look."""
from __future__ import annotations

import base64
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"

BLUE = "#2f6df6"
GREEN = "#22b573"
ORANGE = "#ff9f1c"
PURPLE = "#8b5cf6"
NAVY = "#14264f"
MUTED = "#6b7a99"


def b64_image(name: str) -> str:
    path = ASSETS / name
    if not path.exists():
        return ""
    mime = "image/png" if name.endswith(".png") else "image/jpeg"
    return f"data:{mime};base64," + base64.b64encode(path.read_bytes()).decode()


def build_css() -> str:
    banner = b64_image("banner.jpg")
    side = b64_image("sidebar_house.jpg")
    return f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"], .stApp, button, input, select, textarea {{
  font-family: 'Inter', 'Segoe UI', system-ui, -apple-system, sans-serif;
}}
.stApp {{
  background: linear-gradient(180deg, #e6f0ff 0px, #f3f6fc 260px, #f3f6fc 100%);
  color: {NAVY};
}}
#MainMenu, footer {{ visibility: hidden; }}
header[data-testid="stHeader"] {{ background: transparent; }}
.block-container {{ padding-top: 1.1rem; padding-bottom: 2rem; max-width: 1380px; }}

/* ---------- sidebar ---------- */
section[data-testid="stSidebar"] {{
  background: linear-gradient(180deg, #0c2a6e 0%, #0a1f55 55%, #081845 100%);
  width: 252px !important; min-width: 252px !important;
}}
section[data-testid="stSidebar"] > div:first-child {{ padding-top: 0.6rem; }}
section[data-testid="stSidebar"] * {{ color: #dbe6ff; }}
.brand {{ padding: 6px 6px 18px 6px; }}
.brand .logo {{ font-size: 2.3rem; line-height: 1; }}
.brand .name {{ font-size: 1.45rem; font-weight: 800; color: #fff !important; margin-top: 6px; letter-spacing: -0.3px; }}
.brand .tag {{ font-size: 0.82rem; color: #b9c9ee !important; line-height: 1.35; margin-top: 2px; }}

/* sidebar navigation buttons (same colours as before, no radio circles) */
section[data-testid="stSidebar"] .stButton {{ margin-bottom: 4px; }}
section[data-testid="stSidebar"] .stButton > button {{
  width: 100%; justify-content: flex-start !important; text-align: left !important;
  padding: 11px 14px !important; border-radius: 10px !important; border: none !important;
  background: transparent !important; box-shadow: none !important; color: #dbe6ff !important;
  transition: background .15s ease;
}}
section[data-testid="stSidebar"] .stButton > button div[data-testid="stMarkdownContainer"] {{ width: 100%; text-align: left; }}
section[data-testid="stSidebar"] .stButton > button p {{
  font-size: .95rem !important; font-weight: 600 !important; margin: 0 !important; color: #dbe6ff !important;
}}
section[data-testid="stSidebar"] .stButton > button:hover {{ background: rgba(255,255,255,.08) !important; }}
section[data-testid="stSidebar"] .stButton > button[kind="primary"],
section[data-testid="stSidebar"] button[data-testid="stBaseButton-primary"] {{
  background: #1f6bff !important; box-shadow: 0 6px 16px rgba(31,107,255,.35) !important;
}}
section[data-testid="stSidebar"] .stButton > button[kind="primary"] p,
section[data-testid="stSidebar"] button[data-testid="stBaseButton-primary"] p {{ color: #fff !important; }}

.side-house {{
  margin-top: 26px; border-radius: 14px; height: 150px;
  background: linear-gradient(180deg, rgba(8,24,69,.0) 55%, rgba(8,24,69,.85) 100%), url('{side}') center/cover no-repeat;
}}
.side-tag {{ font-weight: 700; font-size: 1.0rem; line-height: 1.3; color: #fff !important; margin: 14px 4px 6px 4px; }}

/* ---------- hero ---------- */
.hero {{
  position: relative; border-radius: 18px; min-height: 128px; margin-bottom: 18px; overflow: hidden;
  display: flex; align-items: center; padding: 6px 8px;
  background:
    linear-gradient(90deg, #eaf2ff 0%, #eaf2ff 42%, rgba(234,242,255,0) 72%),
    url('{banner}') right center / auto 100% no-repeat, #eaf2ff;
}}
.hero .ico {{ font-size: 3.2rem; margin-right: 14px; }}
.hero h1 {{ font-size: 2.1rem; font-weight: 800; margin: 0; color: {NAVY}; letter-spacing: -0.6px; }}
.hero p {{ margin: 2px 0 0 0; color: #3b4b72; font-size: 1.0rem; font-weight: 500; }}
.hero .badge {{
  position: absolute; right: 18px; top: 12px; background: #1fba7c; color: #fff; font-weight: 600;
  font-size: .8rem; padding: 5px 14px; border-radius: 999px; box-shadow: 0 4px 12px rgba(31,186,124,.35);
}}

/* ---------- KPI cards ---------- */
.kpi {{
  display: flex; align-items: center; gap: 14px; border-radius: 14px; padding: 18px 20px; color: #fff;
  box-shadow: 0 10px 22px rgba(20,38,79,.14); height: 100%; min-height: 92px;
}}
.kpi .icon {{ font-size: 2.1rem; line-height: 1; }}
.kpi .label {{ font-size: .88rem; font-weight: 500; opacity: .92; color: #fff; }}
.kpi .value {{ font-size: 1.75rem; font-weight: 800; letter-spacing: -.5px; color: #fff; line-height: 1.15; }}
.kpi.blue   {{ background: linear-gradient(135deg, #1f6bff, #3b82ff); }}
.kpi.green  {{ background: linear-gradient(135deg, #19a974, #2fcf93); }}
.kpi.purple {{ background: linear-gradient(135deg, #6d3df0, #9b6bff); }}
.kpi.orange {{ background: linear-gradient(135deg, #ff8a1f, #ffb02e); }}

/* ---------- cards (st.container(border=True)) ---------- */
div[data-testid="stVerticalBlockBorderWrapper"] {{
  background: #fff; border: 1px solid #e3eaf7 !important; border-radius: 16px !important;
  box-shadow: 0 6px 20px rgba(20,38,79,.06);
}}
.card-title {{ display: flex; align-items: center; gap: 8px; font-weight: 700; font-size: 1.05rem; color: {NAVY}; margin-bottom: 4px; }}
.card-sub {{ color: {MUTED}; font-size: .9rem; margin-bottom: 8px; }}

/* ---------- prediction result ---------- */
.result {{
  background: #e8f8ef; border: 1px solid #c9ecd8; border-radius: 14px; padding: 22px 14px; text-align: center; height: 100%;
}}
.result .tick {{
  width: 38px; height: 38px; border-radius: 50%; background: #1fba7c; color: #fff; font-size: 1.3rem;
  display: inline-flex; align-items: center; justify-content: center; margin-bottom: 8px;
}}
.result .cap {{ font-weight: 600; color: {NAVY}; font-size: .95rem; }}
.result .big {{ font-size: 2.15rem; font-weight: 800; color: #0f9d63; letter-spacing: -1px; margin: 4px 0 2px 0; }}
.result .small {{ color: {MUTED}; font-size: .88rem; }}

/* ---------- insights ---------- */
.insight {{ display: flex; gap: 10px; align-items: flex-start; margin: 11px 0; font-size: .95rem; line-height: 1.4; color: {NAVY}; }}
.insight .dot {{
  flex: 0 0 22px; height: 22px; border-radius: 50%; background: #1fba7c; color: #fff; font-size: .75rem;
  display: inline-flex; align-items: center; justify-content: center; margin-top: 1px;
}}

/* ---------- widgets ---------- */
div[data-testid="stForm"] {{ border: none; padding: 0; }}
div[data-baseweb="select"] > div, div[data-testid="stNumberInput"] input {{ border-radius: 10px; }}
label[data-testid="stWidgetLabel"] p {{ font-size: .85rem; font-weight: 600; color: #41506f; }}
.stButton > button, div[data-testid="stFormSubmitButton"] > button {{
  background: linear-gradient(135deg, #1f6bff, #3b82ff); color: #fff; border: none; border-radius: 10px;
  font-weight: 700; padding: .6rem 1rem; box-shadow: 0 8px 18px rgba(31,107,255,.3);
}}
.stButton > button:hover, div[data-testid="stFormSubmitButton"] > button:hover {{ filter: brightness(1.06); color: #fff; }}
.stButton > button p, div[data-testid="stFormSubmitButton"] > button p {{ color: #fff; }}

h2.page-title {{ font-size: 1.5rem; font-weight: 800; color: {NAVY}; margin: 6px 0 10px 0; }}
.pill {{ display: inline-block; background: #eaf1ff; color: #1f55cc; border-radius: 999px; padding: 3px 12px; font-size: .8rem; font-weight: 600; margin-right: 6px; }}
</style>
"""
