"""End-to-end smoke test: messy CSV -> clean -> analyze -> PDF + Excel."""
from pathlib import Path

from core.analyzer import analyze
from core.cleaner import clean_dataframe, detect_columns, load_file
from core.excel_report import build_excel
from core.pdf_report import build_pdf

SAMPLE = Path("sample_data/messy_sales.csv")
OUT = Path("sample_data")


def main():
    raw = load_file(SAMPLE.read_bytes(), SAMPLE.name)
    print(f"Loaded: {raw.shape[0]} rows x {raw.shape[1]} cols")
    print(f"Columns: {list(raw.columns)}")

    mapping = detect_columns(raw)
    print(f"Detected mapping: {mapping}")
    for role in ("date", "product", "quantity", "unit_price", "total", "customer"):
        assert role in mapping, f"FAILED to detect: {role}"

    result = clean_dataframe(raw, mapping)
    print("Cleaning log:")
    for line in result.log:
        print(f"  - {line}")
    for w in result.warnings:
        print(f"  ! {w}")
    assert len(result.df) > 300, "too many rows lost"
    assert result.df[mapping["total"]].dtype == "float64"

    report = analyze(result.df, result.mapping)
    print(f"Period: {report.period}")
    for k, v in report.kpis.items():
        print(f"  {k}: {v:,.2f}" if isinstance(v, float) else f"  {k}: {v}")
    assert report.kpis["Total Revenue"] > 0
    assert report.monthly is not None and len(report.monthly) >= 10
    assert report.top_products is not None and len(report.top_products) == 8

    pdf = build_pdf(report, "Demo Sales Report")
    (OUT / "demo_report.pdf").write_bytes(pdf)
    print(f"PDF: {len(pdf):,} bytes -> sample_data/demo_report.pdf")
    assert pdf[:4] == b"%PDF"

    xlsx = build_excel(result.df, report, "Demo Sales Report")
    (OUT / "demo_report.xlsx").write_bytes(xlsx)
    print(f"Excel: {len(xlsx):,} bytes -> sample_data/demo_report.xlsx")

    print("\nALL CHECKS PASSED")


if __name__ == "__main__":
    main()
