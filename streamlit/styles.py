"""Visual styling for the dashboard (custom CSS).

Streamlit lets us inject CSS with st.markdown(..., unsafe_allow_html=True).
The CSS only changes how things LOOK; it does not touch any data or logic.
Fonts: "Cinzel" (royal capitals) for headings and "Cormorant Garamond" (elegant serif) for text,
loaded from Google Fonts. If the fonts cannot load (no internet) the browser uses Georgia / serif.
"""
import streamlit as st

ORANGE = "#f97316"
GOLD = "#fbbf24"

STYLE_SHEET = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Cinzel:wght@500;700&family=Cormorant+Garamond:wght@500;600;700&display=swap');

/* ---------- Main page ---------- */
html, body, [data-testid="stAppViewContainer"] {
    font-family: 'Cormorant Garamond', Georgia, serif;
    font-size: 18px;
}
h1, h2, h3 {
    font-family: 'Cinzel', Georgia, serif !important;
    letter-spacing: 1.5px;
    color: #111111;
}
h1 { border-bottom: 3px solid #f97316; padding-bottom: 6px; }

/* KPI cards */
[data-testid="stMetric"] {
    background: #ffffff;
    border: 1px solid #f3d9bf;
    border-left: 6px solid #f97316;
    border-radius: 10px;
    padding: 14px 18px;
    box-shadow: 0 3px 10px rgba(249, 115, 22, 0.15);
}
[data-testid="stMetricLabel"] {
    font-family: 'Cinzel', Georgia, serif;
    font-size: 13px;
    letter-spacing: 1.5px;
    text-transform: uppercase;
}
[data-testid="stMetricValue"] { font-family: 'Cinzel', Georgia, serif; color: #111111; }

/* ---------- Sidebar ---------- */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #000000 0%, #140b02 55%, #2b1404 100%);
    border-right: 3px solid #f97316;
}
[data-testid="stSidebar"] * { font-family: 'Cormorant Garamond', Georgia, serif; }

/* Brand block at the top of the sidebar */
.brand-box {
    text-align: center;
    padding: 18px 6px 14px 6px;
    margin-bottom: 14px;
    border-bottom: 1px solid #f97316;
}
.brand-crown { font-size: 30px; line-height: 1; }
.brand-name {
    font-family: 'Cinzel', Georgia, serif !important;
    font-size: 21px;
    font-weight: 700;
    letter-spacing: 2px;
    white-space: nowrap;
    background: linear-gradient(90deg, #f97316, #fbbf24, #f97316);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}
.brand-tagline {
    font-size: 13px;
    letter-spacing: 4px;
    text-transform: uppercase;
    color: #d6d3d1;
    margin-top: 4px;
}

/* Section headings in the sidebar (Go to / Filters) */
[data-testid="stSidebar"] h2, [data-testid="stSidebar"] h3 {
    font-family: 'Cinzel', Georgia, serif !important;
    color: #fbbf24 !important;
    font-size: 17px;
    letter-spacing: 3px;
    text-transform: uppercase;
    border-bottom: 1px solid #44403c;
    padding-bottom: 6px;
}
[data-testid="stSidebar"] label p {
    font-size: 16px;
    letter-spacing: 1px;
    color: #fed7aa;
}

/* Page menu: each radio option becomes a card */
[data-testid="stSidebar"] [role="radiogroup"] { display: flex; flex-direction: column; align-items: stretch; gap: 6px; }
[data-testid="stSidebar"] [role="radiogroup"] label {
    background: rgba(255, 255, 255, 0.05);
    border: 1px solid #44403c;
    border-left: 4px solid transparent;
    border-radius: 8px;
    padding: 8px 12px;
    width: 100%;
    box-sizing: border-box;
    transition: all 0.2s ease;
}
[data-testid="stSidebar"] [role="radiogroup"] label:hover {
    background: rgba(249, 115, 22, 0.18);
    border-left: 4px solid #f97316;
    transform: translateX(4px);
}
/* Make every card full width and hide the small round radio button - the whole card is the button */
[data-testid="stSidebar"] label[data-testid="stRadioOption"] { display: flex; width: 100%; }
[data-testid="stSidebar"] label[data-testid="stRadioOption"] > div { width: 100%; }
[data-testid="stSidebar"] label[data-testid="stRadioOption"] > div > div:first-child { display: none; }
[data-testid="stSidebar"] [role="radiogroup"] label p {
    font-size: 18px;
    font-weight: 600;
    letter-spacing: 1px;
    color: #ffffff;
    margin: 0;
}
/* The selected page: orange gradient card with black text */
[data-testid="stSidebar"] [role="radiogroup"] label[data-selected="true"] {
    background: linear-gradient(90deg, #f97316, #fbbf24);
    border-left: 4px solid #ffffff;
    box-shadow: 0 0 14px rgba(249, 115, 22, 0.6);
}
[data-testid="stSidebar"] [role="radiogroup"] label[data-selected="true"] p { color: #000000; font-weight: 700; }

/* Footer notes */
[data-testid="stSidebar"] [data-testid="stCaptionContainer"] { color: #d6d3d1; font-style: italic; }
</style>
"""

BRAND_HTML = """
<div class="brand-box">
    <div class="brand-crown">&#9818;</div>
    <div class="brand-name">CART2INSIGHTS</div>
    <div class="brand-tagline">E-Commerce Analytics</div>
</div>
"""


def apply_styles():
    """Inject the custom CSS into the page."""
    st.markdown(STYLE_SHEET, unsafe_allow_html=True)


def show_brand():
    """Draw the royal brand block (crown, name, tagline) at the top of the sidebar."""
    st.sidebar.markdown(BRAND_HTML, unsafe_allow_html=True)
