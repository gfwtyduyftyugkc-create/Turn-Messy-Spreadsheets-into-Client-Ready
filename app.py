"""ReportForge - turn messy CSV/Excel sales data into professional reports."""
from __future__ import annotations

import streamlit as st

from core import license as lic
from core.analyzer import analyze
from core.cleaner import clean_dataframe, detect_columns, load_file
from core.excel_report import build_excel
from core.pdf_report import build_pdf

st.set_page_config(page_title="ReportForge", page_icon="\U0001F4C8",
                   layout="wide")

ACCENT = "#1F519B"
ACCENT_DARK = "#163B73"
LIGHT = "#EEF3FA"

st.markdown(f"""
<style>
    #MainMenu, footer, header {{visibility: hidden;}}
    .block-container {{ padding-top: 1.2rem; max-width: 1100px; }}

    .rf-hero {{
        background: linear-gradient(135deg, {ACCENT} 0%, {ACCENT_DARK} 100%);
        border-radius: 14px;
        padding: 2.1rem 2.4rem;
        margin-bottom: 1.6rem;
        color: white;
    }}
    .rf-hero h1 {{
        font-size: 1.9rem; font-weight: 700; margin: 0 0 .4rem 0; color: white;
    }}
    .rf-hero p {{
        font-size: 1.02rem; opacity: .92; margin: 0; max-width: 640px;
    }}

    div[data-testid="stSidebar"] {{
        background: #fafbfd; border-right: 1px solid #e6eaf0;
    }}

    .rf-card {{
        background: {LIGHT}; border: 1px solid #dfe7f2; border-radius: 10px;
        padding: 1rem 1.1rem; height: 100%;
    }}
    .rf-card b {{ color: {ACCENT_DARK}; }}

    .rf-kpi {{
        background: {LIGHT}; border-radius: 10px; padding: .9rem 1rem;
        border: 1px solid #dfe7f2;
    }}
    .rf-kpi .lbl {{ font-size: .78rem; color: #697078; margin-bottom: .2rem; }}
    .rf-kpi .val {{ font-size: 1.35rem; font-weight: 700; color: {ACCENT_DARK}; }}

    div.stButton > button[kind="primary"] {{
        background: {ACCENT}; border: none; font-weight: 600;
    }}
    div.stButton > button[kind="primary"]:hover {{ background: {ACCENT_DARK}; }}
</style>
""", unsafe_allow_html=True)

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

# ---- restore license from the URL so it survives a page refresh
# (Streamlit's session_state resets on refresh; the license key lives in
# the URL as ?lk=... instead, so bookmarking/reopening the link keeps it active)
qp = st.query_params
if not ss.licensed and (qkey := qp.get("lk")):
    ok, _ = lic.verify_license(qkey)
    if ok:
        ss.licensed = True
        ss.license_key = qkey
    else:
        del qp["lk"]


# ---------------------------------------------------------------- sidebar
with st.sidebar:
    st.title("ReportForge")
    st.caption("Messy spreadsheet in. Professional report out.")

    if ss.licensed:
        st.success("Pro license active - unlimited reports")
        st.caption("Bookmark this page (with the link in your address bar) "
                   "so your license stays active next time you visit.")
        if st.button("Remove license from this browser", use_container_width=True):
            ss.licensed = False
            ss.pop("license_key", None)
            if "lk" in qp:
                del qp["lk"]
            st.rerun()
    else:
        remaining = max(0, FREE_LIMIT - ss.reports_used)
        st.info(f"Free plan: **{remaining} of {FREE_LIMIT}** reports left this session")
        st.markdown("**Unlock unlimited reports**")
        key = st.text_input("License key", type="password",
                            placeholder="XXXXXXXX-XXXXXXXX-XXXXXXXX-XXXXXXXX")
        if st.button("Activate license", use_container_width=True):
            ok, msg = lic.verify_license(key)
            if ok:
                ss.licensed = True
                qp["lk"] = key
                st.success(msg)
                st.rerun()
            else:
                st.error(msg)
        st.link_button("Buy a license - $19", "https://valorixn.gumroad.com/l/dkyvwb",  # TODO: your product URL
                       use_container_width=True)

    st.divider()
    report_title = st.text_input("Report title", value="Sales Report")


# ---------------------------------------------------------------- main
st.markdown(f"""
<div class="rf-hero">
  <h1>Turn messy sales data into a professional report</h1>
  <p>Upload a raw CSV or Excel export - ReportForge cleans it, detects your
  columns, and builds a polished PDF report and formatted Excel workbook in seconds.</p>
</div>
""", unsafe_allow_html=True)

uploaded = st.file_uploader("Upload your file", type=["csv", "xlsx", "xls", "xlsm"])

if not uploaded:
    st.markdown("##### What it handles for you")
    c1, c2, c3 = st.columns(3)
    c1.markdown('<div class="rf-card"><b>Cleans the mess</b><br>Junk header rows, '
               'empty rows, duplicates, extra whitespace, <code>$1,234.50</code> '
               'style values.</div>', unsafe_allow_html=True)
    c2.markdown('<div class="rf-card"><b>Understands your data</b><br>Auto-detects '
               'date, product, quantity, price, customer and region columns.</div>',
               unsafe_allow_html=True)
    c3.markdown('<div class="rf-card"><b>Delivers reports</b><br>KPIs, monthly '
               'trends, top products & customers - as branded PDF + Excel.</div>',
               unsafe_allow_html=True)
    st.stop()

# ---- load
try:
    raw_df = load_file(uploaded.getvalue(), uploaded.name)
except Exception as e:
    st.error(f"Could not read this file: {e}")
    st.stop()

if raw_df.empty:
    st.error("The file appears to be empty.")
    st.stop()

st.subheader("1. Preview")
st.caption(f"{len(raw_df):,} rows x {len(raw_df.columns)} columns detected")
st.dataframe(raw_df.head(50), use_container_width=True, height=240)

# ---- column mapping
st.subheader("2. Confirm column mapping")
auto = detect_columns(raw_df)
cols = ["(none)"] + [str(c) for c in raw_df.columns]
mapping: dict = {}
grid = st.columns(4)
for i, role in enumerate(ROLES):
    default = auto.get(role, "(none)")
    idx = cols.index(str(default)) if str(default) in cols else 0
    choice = grid[i % 4].selectbox(ROLE_LABELS[role], cols, index=idx, key=f"map_{role}")
    if choice != "(none)":
        mapping[role] = choice

if "total" not in mapping and not {"quantity", "unit_price"} <= mapping.keys():
    st.warning("Select a **Total / Revenue** column (or both Quantity and Unit Price) "
               "to build the report.")
    st.stop()

# ---- generate
st.subheader("3. Generate your report")
limit_reached = not ss.licensed and ss.reports_used >= FREE_LIMIT
if limit_reached:
    st.error("You've used all your free reports for this session. "
             "Enter a license key in the sidebar to continue.")

if st.button("Clean data & build report", type="primary", disabled=limit_reached):
    with st.spinner("Cleaning data and building your report..."):
        try:
            result = clean_dataframe(raw_df, mapping)
            report = analyze(result.df, result.mapping)
            pdf_bytes = build_pdf(report, title=report_title)
            xlsx_bytes = build_excel(result.df, report, title=report_title)
        except Exception as e:
            st.error(f"Something went wrong while building the report: {e}")
            st.stop()

    ss.reports_used += 1

    st.success(f"Done! Cleaned {len(result.df):,} rows.")
    with st.expander("What was cleaned", expanded=False):
        for line in result.log:
            st.markdown(f"- {line}")
        for warn in result.warnings:
            st.warning(warn)

    k = report.kpis
    kcols = st.columns(min(4, len(k)))
    for i, (label, value) in enumerate(list(k.items())[:4]):
        if isinstance(value, (int, float)):
            text = f"{value:,.0f}" if float(value).is_integer() else f"{value:,.2f}"
        else:
            text = str(value)
        kcols[i].markdown(
            f'<div class="rf-kpi"><div class="lbl">{label}</div>'
            f'<div class="val">{text}</div></div>', unsafe_allow_html=True)

    if report.monthly is not None and len(report.monthly) > 1:
        st.bar_chart(report.monthly.set_index("month")["revenue"])

    d1, d2 = st.columns(2)
    base = report_title.lower().replace(" ", "_")
    d1.download_button("Download PDF report", pdf_bytes, f"{base}.pdf",
                       "application/pdf", use_container_width=True)
    d2.download_button("Download Excel workbook", xlsx_bytes, f"{base}.xlsx",
                       "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                       use_container_width=True)

    st.dataframe(result.df.head(100), use_container_width=True, height=280)