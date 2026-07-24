"""ReportForge — dark 3D theme. Glassmorphism + Neon + Cosmic + Immersive."""
from __future__ import annotations

import streamlit as st

from core import license as lic
from core.analyzer import analyze
from core.cleaner import clean_dataframe, detect_columns, load_file
from core.excel_report import build_excel
from core.pdf_report import build_pdf

st.set_page_config(
    page_title="ReportForge",
    page_icon=":chart_with_upwards_trend:",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ══════════════════════════════════════════════════════════════════════
# DESIGN TOKENS — Dark 3D (Glassmorphism + Neon + Cosmic)
# ══════════════════════════════════════════════════════════════════════
# Glassmorphism: frosted glass, translucent layers, blur, luminous borders
# Neon: electric glow, high-contrast neon accents
# Cosmic: futuristic sci-fi dark theme, vibrant accents
# Immersive: thick borders, hard offset shadows, skewed elements

C = {
    "bg":          "#0A0A0F",
    "bg_card":     "rgba(18, 18, 30, 0.7)",
    "bg_glass":    "rgba(255, 255, 255, 0.03)",
    "surface":     "#12121A",
    "border":      "rgba(255, 255, 255, 0.08)",
    "border_glow": "rgba(0, 212, 255, 0.25)",
    "text":        "#E8EAED",
    "text_sec":    "#9AA0A6",
    "text_muted":  "#5F6368",
    "cyan":        "#00D4FF",
    "cyan_dim":    "rgba(0, 212, 255, 0.15)",
    "purple":      "#A855F7",
    "purple_dim":  "rgba(168, 85, 247, 0.15)",
    "pink":        "#EC4899",
    "green":       "#10B981",
    "green_dim":   "rgba(16, 185, 129, 0.15)",
    "amber":       "#F59E0B",
    "red":         "#EF4444",
}

# ══════════════════════════════════════════════════════════════════════
# CSS — Full dark 3D design system
# ══════════════════════════════════════════════════════════════════════
st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&display=swap');

/* ── Global reset ──────────────────────────────────────── */
#MainMenu, footer, header {{visibility: hidden;}}
.stDeployButton {{display: none;}}

html, body, [class*="css"] {{
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif !important;
}}

.block-container {{
    padding-top: 1.5rem !important;
    padding-bottom: 1rem !important;
    max-width: 1200px;
    background: {C['bg']} !important;
}}

/* ── Streamlit dark overrides ──────────────────────────── */
.stApp {{
    background: {C['bg']} !important;
}}
.stApp > header {{background: transparent !important;}}

/* ── Sidebar ───────────────────────────────────────────── */
div[data-testid="stSidebar"] {{
    background: rgba(10, 10, 15, 0.95) !important;
    border-right: 1px solid {C['border']} !important;
    backdrop-filter: blur(20px);
}}
div[data-testid="stSidebar"] .stMarkdown h1,
div[data-testid="stSidebar"] .stMarkdown h3,
div[data-testid="stSidebar"] .stMarkdown p {{
    color: {C['text']} !important;
}}

/* ── 3D Hero section ───────────────────────────────────── */
.rf-hero {{
    position: relative;
    background: linear-gradient(135deg, rgba(0,212,255,.12) 0%, rgba(168,85,247,.10) 50%, rgba(236,72,153,.08) 100%);
    border: 1px solid rgba(0, 212, 255, 0.2);
    border-radius: 20px;
    padding: 3rem 3rem;
    margin-bottom: 2.5rem;
    overflow: hidden;
    backdrop-filter: blur(10px);
    box-shadow:
        0 0 40px rgba(0, 212, 255, 0.08),
        0 0 80px rgba(168, 85, 247, 0.05),
        0 20px 60px rgba(0, 0, 0, 0.5);
    transform: perspective(1000px) rotateX(1deg);
    transition: transform 0.4s ease, box-shadow 0.4s ease;
}}
.rf-hero:hover {{
    transform: perspective(1000px) rotateX(0deg) translateY(-4px);
    box-shadow:
        0 0 60px rgba(0, 212, 255, 0.15),
        0 0 100px rgba(168, 85, 247, 0.08),
        0 30px 80px rgba(0, 0, 0, 0.6);
}}
.rf-hero::before {{
    content: '';
    position: absolute;
    top: -100px; right: -100px;
    width: 400px; height: 400px;
    background: radial-gradient(circle, rgba(0,212,255,.15) 0%, transparent 70%);
    border-radius: 50%;
    animation: float 8s ease-in-out infinite;
}}
.rf-hero::after {{
    content: '';
    position: absolute;
    bottom: -80px; left: -80px;
    width: 300px; height: 300px;
    background: radial-gradient(circle, rgba(168,85,247,.12) 0%, transparent 70%);
    border-radius: 50%;
    animation: float 10s ease-in-out infinite reverse;
}}
.rf-hero * {{ position: relative; z-index: 1; }}
.rf-hero h1 {{
    font-size: 2.4rem !important;
    font-weight: 900 !important;
    letter-spacing: -0.04em;
    line-height: 1.1;
    margin: 0 0 .7rem 0 !important;
    background: linear-gradient(135deg, {C['cyan']} 0%, {C['purple']} 50%, {C['pink']} 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    text-shadow: none;
}}
.rf-hero p {{
    font-size: 1.05rem;
    margin: 0;
    max-width: 620px;
    line-height: 1.65;
    color: {C['text_sec']} !important;
}}

/* ── 3D floating orbs ──────────────────────────────────── */
.rf-orb {{
    position: absolute;
    border-radius: 50%;
    filter: blur(60px);
    opacity: 0.4;
    animation: float 6s ease-in-out infinite;
    pointer-events: none;
}}

@keyframes float {{
    0%, 100% {{ transform: translateY(0px) scale(1); }}
    50% {{ transform: translateY(-20px) scale(1.05); }}
}}

@keyframes pulse-glow {{
    0%, 100% {{ box-shadow: 0 0 20px rgba(0,212,255,.2), 0 0 40px rgba(0,212,255,.1); }}
    50% {{ box-shadow: 0 0 30px rgba(0,212,255,.3), 0 0 60px rgba(0,212,255,.15); }}
}}

@keyframes tilt-card {{
    0%, 100% {{ transform: perspective(800px) rotateY(0deg) rotateX(0deg); }}
    25% {{ transform: perspective(800px) rotateY(2deg) rotateX(1deg); }}
    75% {{ transform: perspective(800px) rotateY(-1deg) rotateX(-1deg); }}
}}

/* ── 3D Glass cards ────────────────────────────────────── */
.rf-glass {{
    background: {C['bg_card']};
    border: 1px solid {C['border']};
    border-radius: 16px;
    padding: 1.6rem;
    height: 100%;
    backdrop-filter: blur(12px);
    box-shadow:
        0 4px 16px rgba(0, 0, 0, 0.3),
        0 1px 4px rgba(0, 0, 0, 0.2),
        inset 0 1px 0 rgba(255, 255, 255, 0.05);
    transform: perspective(800px) translateZ(0);
    transition: all 0.35s cubic-bezier(0.25, 0.46, 0.45, 0.94);
}}
.rf-glass:hover {{
    border-color: {C['border_glow']};
    box-shadow:
        0 8px 32px rgba(0, 0, 0, 0.4),
        0 0 30px rgba(0, 212, 255, 0.08),
        inset 0 1px 0 rgba(255, 255, 255, 0.08);
    transform: perspective(800px) translateZ(8px) translateY(-4px);
}}
.rf-glass .icon {{
    width: 48px; height: 48px;
    border-radius: 12px;
    display: flex; align-items: center; justify-content: center;
    font-size: 1.4rem;
    margin-bottom: 1rem;
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.3);
}}
.rf-glass .icon.cyan  {{ background: {C['cyan_dim']}; border: 1px solid rgba(0,212,255,.2); }}
.rf-glass .icon.green {{ background: {C['green_dim']}; border: 1px solid rgba(16,185,129,.2); }}
.rf-glass .icon.purple{{ background: {C['purple_dim']}; border: 1px solid rgba(168,85,247,.2); }}
.rf-glass h4 {{
    font-size: .95rem !important;
    font-weight: 700 !important;
    margin: 0 0 .4rem 0 !important;
    color: {C['text']} !important;
}}
.rf-glass p {{
    font-size: .85rem !important;
    color: {C['text_sec']} !important;
    margin: 0 !important;
    line-height: 1.55 !important;
}}

/* ── 3D KPI cards (neumorphism + neon glow) ────────────── */
.rf-kpi {{
    background: {C['bg_card']};
    border: 1px solid {C['border']};
    border-radius: 16px;
    padding: 1.2rem 1.3rem;
    backdrop-filter: blur(10px);
    box-shadow:
        0 4px 16px rgba(0, 0, 0, 0.3),
        inset 0 1px 0 rgba(255, 255, 255, 0.04);
    transform: perspective(600px) translateZ(0);
    transition: all 0.3s ease;
    position: relative;
    overflow: hidden;
}}
.rf-kpi::before {{
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 3px;
    background: linear-gradient(90deg, {C['cyan']}, {C['purple']});
    border-radius: 16px 16px 0 0;
    opacity: 0;
    transition: opacity 0.3s;
}}
.rf-kpi:hover {{
    transform: perspective(600px) translateZ(6px) translateY(-3px);
    box-shadow:
        0 8px 24px rgba(0, 0, 0, 0.4),
        0 0 20px rgba(0, 212, 255, 0.06),
        inset 0 1px 0 rgba(255, 255, 255, 0.06);
    border-color: {C['border_glow']};
}}
.rf-kpi:hover::before {{ opacity: 1; }}
.rf-kpi .label {{
    font-size: .7rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: .08em;
    color: {C['text_muted']};
    margin-bottom: .4rem;
}}
.rf-kpi .value {{
    font-size: 1.6rem;
    font-weight: 900;
    letter-spacing: -0.03em;
    background: linear-gradient(135deg, {C['cyan']}, {C['text']});
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    line-height: 1.2;
}}

/* ── Section headers ───────────────────────────────────── */
.rf-section {{
    font-size: 1.1rem !important;
    font-weight: 700 !important;
    letter-spacing: -0.01em;
    color: {C['text']} !important;
    margin: 2rem 0 .8rem 0 !important;
    padding-bottom: .5rem;
    border-bottom: 1px solid {C['border']};
    display: flex;
    align-items: center;
    gap: .5rem;
}}
.rf-section::before {{
    content: '';
    width: 4px;
    height: 18px;
    background: linear-gradient(180deg, {C['cyan']}, {C['purple']});
    border-radius: 2px;
}}

/* ── Buttons — immersive skewed style ──────────────────── */
.stButton > button {{
    border-radius: 12px !important;
    font-weight: 700 !important;
    letter-spacing: .02em;
    transition: all .2s !important;
    border: 1px solid {C['border']} !important;
    padding: .6rem 1.4rem !important;
}}
.stButton > button[kind="primary"] {{
    background: linear-gradient(135deg, {C['cyan']}, {C['purple']}) !important;
    color: {C['bg']} !important;
    border: none !important;
    box-shadow:
        0 4px 16px rgba(0, 212, 255, 0.3),
        0 0 40px rgba(0, 212, 255, 0.1) !important;
}}
.stButton > button[kind="primary"]:hover {{
    box-shadow:
        0 6px 24px rgba(0, 212, 255, 0.4),
        0 0 60px rgba(0, 212, 255, 0.15) !important;
    transform: translateY(-2px) !important;
}}
.stButton > button:not([kind="primary"]) {{
    background: {C['bg_card']} !important;
    color: {C['text']} !important;
}}
.stButton > button:not([kind="primary"]):hover {{
    border-color: {C['cyan']} !important;
    box-shadow: 0 0 20px rgba(0, 212, 255, 0.1) !important;
}}

/* ── Download buttons ──────────────────────────────────── */
.rf-dl {{
    display: flex; align-items: center; justify-content: center;
    gap: .6rem; padding: .9rem 1.2rem;
    border-radius: 12px; font-weight: 700; font-size: .9rem;
    border: 1px solid {C['border']};
    background: {C['bg_card']};
    color: {C['text']};
    backdrop-filter: blur(8px);
    transition: all .25s;
    cursor: pointer;
    text-decoration: none;
    box-shadow: 0 4px 12px rgba(0,0,0,.3);
}}
.rf-dl:hover {{
    border-color: {C['cyan']};
    box-shadow: 0 0 24px rgba(0,212,255,.12), 0 8px 24px rgba(0,0,0,.4);
    transform: translateY(-2px);
}}

/* ── Badge ─────────────────────────────────────────────── */
.rf-badge {{
    display: inline-flex; align-items: center; gap: .45rem;
    padding: .4rem .85rem; border-radius: 20px;
    font-size: .78rem; font-weight: 700;
    backdrop-filter: blur(8px);
}}
.rf-badge.pro {{
    background: {C['green_dim']};
    color: {C['green']};
    border: 1px solid rgba(16,185,129,.25);
}}
.rf-badge.free {{
    background: {C['cyan_dim']};
    color: {C['cyan']};
    border: 1px solid rgba(0,212,255,.25);
}}
.rf-badge .dot {{
    width: 7px; height: 7px; border-radius: 50%;
    animation: pulse-glow-dot 2s ease-in-out infinite;
}}
.rf-badge.pro .dot {{ background: {C['green']}; }}
.rf-badge.free .dot {{ background: {C['cyan']}; }}
@keyframes pulse-glow-dot {{
    0%, 100% {{ box-shadow: 0 0 4px currentColor; }}
    50% {{ box-shadow: 0 0 10px currentColor; }}
}}

/* ── Success banner ────────────────────────────────────── */
.rf-success {{
    background: {C['green_dim']};
    border: 1px solid rgba(16,185,129,.25);
    border-radius: 12px;
    padding: .85rem 1.2rem;
    margin: .8rem 0;
    font-weight: 700;
    color: {C['green']};
    box-shadow: 0 0 20px rgba(16,185,129,.08);
}}

/* ── Expander ──────────────────────────────────────────── */
details[data-testid="stExpander"] {{
    background: {C['bg_card']} !important;
    border: 1px solid {C['border']} !important;
    border-radius: 12px !important;
    backdrop-filter: blur(10px);
    box-shadow: 0 4px 16px rgba(0,0,0,.3) !important;
}}

/* ── Dataframe ─────────────────────────────────────────── */
.stDataFrame {{
    border: 1px solid {C['border']};
    border-radius: 12px;
    overflow: hidden;
    box-shadow: 0 4px 16px rgba(0,0,0,.3);
}}

/* ── Divider ───────────────────────────────────────────── */
hr {{
    border: none;
    border-top: 1px solid {C['border']};
    margin: 1rem 0;
}}

/* ── Input fields ──────────────────────────────────────── */
.stTextInput input,
.stSelectbox div[data-baseweb="select"] {{
    background: {C['bg_card']} !important;
    border-color: {C['border']} !important;
    color: {C['text']} !important;
}}

/* ── Get Pro Key button ────────────────────────────────── */
.rf-pro-btn {{
    display: inline-flex;
    align-items: center;
    gap: .5rem;
    padding: .55rem 1.2rem;
    border-radius: 10px;
    font-size: .85rem;
    font-weight: 700;
    letter-spacing: .02em;
    background: linear-gradient(135deg, rgba(168,85,247,.18) 0%, rgba(0,212,255,.10) 100%);
    border: 1px solid rgba(168,85,247,.35);
    color: {C['purple']};
    cursor: pointer;
    transition: all .25s;
    text-decoration: none;
    box-shadow: 0 0 20px rgba(168,85,247,.10);
    float: right;
    margin-bottom: .5rem;
}}
.rf-pro-btn:hover {{
    border-color: {C['purple']};
    box-shadow: 0 0 30px rgba(168,85,247,.2), 0 4px 16px rgba(0,0,0,.3);
    transform: translateY(-2px);
    color: {C['text']};
}}
div[data-testid="stButton"] > button[kind="secondary"][aria-describedby="_pro_btn"] {{
    background: linear-gradient(135deg, rgba(168,85,247,.18), rgba(0,212,255,.08)) !important;
    border: 1px solid rgba(168,85,247,.35) !important;
    color: {C['purple']} !important;
    font-weight: 700 !important;
    box-shadow: 0 0 20px rgba(168,85,247,.10) !important;
    float: right;
}}
div[data-testid="stButton"] > button[kind="secondary"][aria-describedby="_pro_btn"]:hover {{
    border-color: {C['purple']} !important;
    box-shadow: 0 0 30px rgba(168,85,247,.2), 0 4px 16px rgba(0,0,0,.3) !important;
    transform: translateY(-2px);
}}
/* ── Dialog overlay styling ─────────────────────────────── */
div[data-testid="stDialog"] {{
    background: rgba(10, 10, 15, 0.92) !important;
    backdrop-filter: blur(12px);
}}
div[data-testid="stDialog"] > div {{
    background: {C['surface']} !important;
    border: 1px solid {C['border_glow']} !important;
    border-radius: 20px !important;
    box-shadow: 0 0 60px rgba(0,212,255,.1), 0 20px 60px rgba(0,0,0,.6) !important;
}}

/* ── Scrollbar ─────────────────────────────────────────── */
::-webkit-scrollbar {{ width: 8px; }}
::-webkit-scrollbar-track {{ background: {C['bg']}; }}
::-webkit-scrollbar-thumb {{ background: rgba(255,255,255,.12); border-radius: 4px; }}
::-webkit-scrollbar-thumb:hover {{ background: rgba(255,255,255,.2); }}
</style>
""", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════
# CONSTANTS
# ══════════════════════════════════════════════════════════════════════
FREE_LIMIT = lic.get_free_limit()
ROLES = ["date", "product", "quantity", "unit_price", "total",
         "customer", "category", "region"]
ROLE_LABELS = {
    "date": "Date", "product": "Product / Item", "quantity": "Quantity",
    "unit_price": "Unit Price", "total": "Total / Revenue",
    "customer": "Customer", "category": "Category", "region": "Region / Country",
}

ss = st.session_state
ss.setdefault("reports_used", 0)
ss.setdefault("licensed", False)

# restore license from URL
qp = st.query_params
if not ss.licensed and (qkey := qp.get("lk")):
    ok, _ = lic.verify_license(qkey)
    if ok:
        ss.licensed = True
        ss.license_key = qkey
    else:
        del qp["lk"]


@st.dialog("Activate License")
def _license_dialog():
    st.markdown("##### Enter your license key")
    st.caption("Purchase a key from Gumroad, then paste it here.")
    dkey = st.text_input("License key", type="password",
                         placeholder="XXXX-XXXX-XXXX-XXXX",
                         label_visibility="collapsed",
                         key="_dlg_key")
    c1, c2 = st.columns([1, 1])
    with c1:
        if st.button("Activate", type="primary", use_container_width=True):
            if not dkey.strip():
                st.error("Please enter a key.")
            else:
                ok, msg = lic.verify_license(dkey.strip())
                if ok:
                    ss.licensed = True
                    ss.license_key = dkey.strip()
                    qp["lk"] = dkey.strip()
                    st.success(msg)
                    st.rerun()
                else:
                    st.error(msg)
    with c2:
        st.link_button("Get a key", "https://valorixn.gumroad.com/l/dkyvwb",
                       use_container_width=True)

# ══════════════════════════════════════════════════════════════════════
# SIDEBAR
# ══════════════════════════════════════════════════════════════════════
with st.sidebar:
    st.markdown("### ReportForge")
    st.caption("Messy spreadsheet in. Professional report out.")

    if ss.licensed:
        st.markdown(
            '<div class="rf-badge pro"><span class="dot"></span> Pro license active</div>',
            unsafe_allow_html=True,
        )
        st.caption("Bookmark this page so your license stays active next visit.")
        if st.button("Remove license", use_container_width=True):
            ss.licensed = False
            ss.pop("license_key", None)
            if "lk" in qp:
                del qp["lk"]
            st.rerun()
    else:
        remaining = max(0, FREE_LIMIT - ss.reports_used)
        st.markdown(
            f'<div class="rf-badge free"><span class="dot"></span>'
            f' Free plan: {remaining}/{FREE_LIMIT} reports</div>',
            unsafe_allow_html=True,
        )
        st.markdown("**Unlock unlimited reports**")
        key = st.text_input("License key", type="password",
                            placeholder="XXXX-XXXX-XXXX-XXXX")
        if st.button("Activate license", use_container_width=True):
            ok, msg = lic.verify_license(key)
            if ok:
                ss.licensed = True
                qp["lk"] = key
                st.success(msg)
                st.rerun()
            else:
                st.error(msg)
        st.link_button(
            "Buy a license — $19",
            "https://valorixn.gumroad.com/l/dkyvwb",
            use_container_width=True,
        )

    st.divider()
    report_title = st.text_input("Report title", value="Sales Report")

# ══════════════════════════════════════════════════════════════════════
# MAIN — HERO (3D glassmorphism)
# ══════════════════════════════════════════════════════════════════════
if not ss.licensed:
    if st.button("Get Pro Key", key="_pro_btn", use_container_width=False):
        _license_dialog()

st.markdown(f"""
<div class="rf-hero">
    <h1>Turn messy data into<br>professional reports</h1>
    <p>Upload a raw CSV or Excel export. ReportForge cleans it, detects your
    columns, and builds a polished PDF report + formatted Excel workbook
    in seconds.</p>
</div>
""", unsafe_allow_html=True)

uploaded = st.file_uploader(
    "Upload your file", type=["csv", "xlsx", "xls", "xlsm"],
    label_visibility="collapsed",
)

# ── Landing state — 3D glass cards ───────────────────────────────────
if not uploaded:
    st.markdown('<p class="rf-section">What it handles for you</p>',
                unsafe_allow_html=True)
    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown("""
        <div class="rf-glass">
            <div class="icon cyan">&#128295;</div>
            <h4>Cleans the mess</h4>
            <p>Junk header rows, empty rows, duplicates, extra whitespace,
            <code>$1,234.50</code> currency values, mixed date formats.</p>
        </div>""", unsafe_allow_html=True)
    with c2:
        st.markdown("""
        <div class="rf-glass">
            <div class="icon green">&#128269;</div>
            <h4>Understands your data</h4>
            <p>Auto-detects date, product, quantity, price, customer and
            region columns — even with different names or languages.</p>
        </div>""", unsafe_allow_html=True)
    with c3:
        st.markdown("""
        <div class="rf-glass">
            <div class="icon purple">&#128202;</div>
            <h4>Delivers reports</h4>
            <p>KPIs, monthly trends, top products &amp; customers — as
            branded PDF + formatted Excel workbook.</p>
        </div>""", unsafe_allow_html=True)
    st.stop()

# ── Load file ─────────────────────────────────────────────────────────
try:
    raw_df = load_file(uploaded.getvalue(), uploaded.name)
except Exception as e:
    st.error(f"Could not read this file: {e}")
    st.stop()

if raw_df.empty:
    st.error("The file appears to be empty.")
    st.stop()

# ── Step 1: Preview ──────────────────────────────────────────────────
st.markdown('<p class="rf-section">1 &middot; Preview</p>', unsafe_allow_html=True)
st.caption(f"{len(raw_df):,} rows x {len(raw_df.columns)} columns detected")
st.dataframe(raw_df.head(50), use_container_width=True, height=260)

# ── Step 2: Column mapping ───────────────────────────────────────────
st.markdown('<p class="rf-section">2 &middot; Confirm column mapping</p>',
            unsafe_allow_html=True)
auto = detect_columns(raw_df)
cols = ["(none)"] + [str(c) for c in raw_df.columns]
mapping: dict = {}

grid = st.columns(4)
for i, role in enumerate(ROLES):
    default = auto.get(role, "(none)")
    idx = cols.index(str(default)) if str(default) in cols else 0
    choice = grid[i % 4].selectbox(
        ROLE_LABELS[role], cols, index=idx, key=f"map_{role}")
    if choice != "(none)":
        mapping[role] = choice

if "total" not in mapping and not {"quantity", "unit_price"} <= mapping.keys():
    st.warning(
        "Select a **Total / Revenue** column (or both Quantity and Unit Price) "
        "to build the report."
    )
    st.stop()

# ── Step 3: Generate ─────────────────────────────────────────────────
st.markdown('<p class="rf-section">3 &middot; Generate your report</p>',
            unsafe_allow_html=True)

limit_reached = not ss.licensed and ss.reports_used >= FREE_LIMIT
if limit_reached:
    st.error(
        "You've used all your free reports for this session. "
        "Enter a license key in the sidebar to continue."
    )

if st.button("Clean data & build report", type="primary",
             disabled=limit_reached, use_container_width=False):
    with st.spinner("Cleaning data and building your report..."):
        try:
            result = clean_dataframe(raw_df, mapping)
            report = analyze(result.df, result.mapping)
            pdf_bytes = build_pdf(report, title=report_title)
            xlsx_bytes = build_excel(result.df, report, title=report_title)
        except Exception as e:
            st.error(f"Something went wrong: {e}")
            st.stop()

    ss.reports_used += 1

    st.markdown(
        f'<div class="rf-success">&#10003; Done! Cleaned {len(result.df):,} rows.</div>',
        unsafe_allow_html=True,
    )

    with st.expander("What was cleaned"):
        for line in result.log:
            st.markdown(f"- {line}")
        for warn in result.warnings:
            st.warning(warn)

    # ── KPIs (3D neon glow) ──────────────────────────────────────────
    k = report.kpis
    kcols = st.columns(min(4, len(k)))
    for i, (label, value) in enumerate(list(k.items())[:4]):
        if isinstance(value, (int, float)):
            text = f"{value:,.0f}" if float(value).is_integer() else f"{value:,.2f}"
        else:
            text = str(value)
        kcols[i].markdown(
            f'<div class="rf-kpi">'
            f'<div class="label">{label}</div>'
            f'<div class="value">{text}</div>'
            f'</div>',
            unsafe_allow_html=True,
        )

    # ── Chart ─────────────────────────────────────────────────────────
    if report.monthly is not None and len(report.monthly) > 1:
        st.markdown('<p class="rf-section" style="margin-top:1.5rem">'
                    'Revenue by month</p>', unsafe_allow_html=True)
        st.bar_chart(report.monthly.set_index("month")["revenue"])

    # ── Downloads ─────────────────────────────────────────────────────
    st.markdown('<p class="rf-section">Download</p>', unsafe_allow_html=True)
    d1, d2 = st.columns(2)
    base = report_title.lower().replace(" ", "_")
    with d1:
        st.download_button(
            "Download PDF report",
            pdf_bytes, f"{base}.pdf", "application/pdf",
            use_container_width=True,
        )
    with d2:
        st.download_button(
            "Download Excel workbook",
            xlsx_bytes, f"{base}.xlsx",
            "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True,
        )

    st.dataframe(result.df.head(100), use_container_width=True, height=280)
