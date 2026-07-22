"""Data cleaning engine: turns messy CSV/Excel sales data into a clean DataFrame."""
from __future__ import annotations

import io
import re
from dataclasses import dataclass, field

import pandas as pd

# Column role detection keywords (lowercase, checked as substrings)
COLUMN_KEYWORDS = {
    "date": ["date", "time", "day", "created", "ordered", "purchased", "invoice date"],
    "product": ["product", "item", "sku", "title", "name", "description", "service"],
    "quantity": ["qty", "quantity", "units", "count", "pcs", "pieces", "amount sold"],
    "unit_price": ["unit price", "price", "rate", "unit cost", "price per"],
    "total": ["total", "revenue", "sales", "amount", "subtotal", "line total", "value", "sum"],
    "customer": ["customer", "client", "buyer", "account", "purchaser", "company", "email"],
    "category": ["category", "type", "group", "department", "segment"],
    "region": ["region", "country", "state", "city", "location", "area", "market"],
}

CURRENCY_RE = re.compile(r"[^\d\-\.,()]")


@dataclass
class CleanResult:
    df: pd.DataFrame
    mapping: dict            # role -> original column name
    log: list = field(default_factory=list)   # human-readable cleaning actions
    warnings: list = field(default_factory=list)


# ---------------------------------------------------------------- loading

def load_file(file_bytes: bytes, filename: str) -> pd.DataFrame:
    """Load CSV or Excel from raw bytes, tolerating junk rows above the header."""
    name = filename.lower()
    if name.endswith((".xlsx", ".xls", ".xlsm")):
        raw = pd.read_excel(io.BytesIO(file_bytes), header=None)
    else:
        raw = _read_csv_flexible(file_bytes)
    return _promote_header(raw)


def _read_csv_flexible(file_bytes: bytes) -> pd.DataFrame:
    # decode a sample to pick encoding + delimiter deterministically
    text, encoding = None, "utf-8"
    for enc in ("utf-8-sig", "utf-8", "cp1252", "latin-1"):
        try:
            text = file_bytes.decode(enc)
            encoding = enc
            break
        except UnicodeDecodeError:
            continue
    if text is None:
        text, encoding = file_bytes.decode("latin-1", errors="replace"), "latin-1"

    lines = [ln for ln in text.splitlines() if ln.strip()][:50]
    best_sep, best_score = ",", -1.0
    for sep in (",", ";", "\t", "|"):
        counts = [ln.count(sep) for ln in lines]
        positive = [c for c in counts if c > 0]
        if not positive:
            continue
        # favor separators that appear consistently on most lines
        consistency = positive.count(max(set(positive), key=positive.count)) / len(lines)
        score = consistency * (sum(positive) / len(lines))
        if score > best_score:
            best_sep, best_score = sep, score

    # widest row wins: pass explicit column names so early junk rows
    # (fewer fields) don't shrink the frame or get later rows skipped
    n_cols = max(ln.count(best_sep) for ln in lines) + 1
    return pd.read_csv(
        io.BytesIO(file_bytes), header=None, sep=best_sep,
        names=range(n_cols), engine="python", encoding=encoding,
        skip_blank_lines=True, on_bad_lines="skip",
    )


def _promote_header(raw: pd.DataFrame) -> pd.DataFrame:
    """Find the most likely header row (first row where most cells are non-numeric text)."""
    best_idx, best_score = 0, -1.0
    for i in range(min(10, len(raw))):
        row = raw.iloc[i]
        non_null = row.notna().sum()
        if non_null == 0:
            continue
        texty = sum(
            1 for v in row
            if isinstance(v, str) and v.strip() and not _looks_numeric(v)
        )
        score = (texty / len(row)) + (non_null / len(row)) * 0.5
        if score > best_score:
            best_score, best_idx = score, i
    df = raw.iloc[best_idx + 1:].copy()
    df.columns = [str(c).strip() if pd.notna(c) else f"column_{j}"
                  for j, c in enumerate(raw.iloc[best_idx])]
    return df.reset_index(drop=True)


def _looks_numeric(v: str) -> bool:
    try:
        float(CURRENCY_RE.sub("", str(v)).replace(",", "").replace("(", "-").replace(")", ""))
        return True
    except ValueError:
        return False


# ---------------------------------------------------------------- column mapping

def detect_columns(df: pd.DataFrame) -> dict:
    """Map roles (date, product, total, ...) to column names using name + content heuristics."""
    mapping: dict = {}
    used: set = set()
    cols = list(df.columns)

    def claim(role: str, col: str):
        mapping[role] = col
        used.add(col)

    # 1) name-based matching (exact-ish first: keyword order matters)
    for role, keywords in COLUMN_KEYWORDS.items():
        for kw in keywords:
            hit = next(
                (c for c in cols if c not in used and kw in str(c).lower()), None)
            if hit:
                claim(role, hit)
                break

    # 2) content-based fallbacks
    if "date" not in mapping:
        for c in cols:
            if c in used:
                continue
            # numbers like '1.234,50' can be misread as dates - numeric wins
            if clean_numeric(df[c]).notna().mean() > 0.5:
                continue
            parsed = pd.to_datetime(df[c], errors="coerce", format="mixed", dayfirst=False)
            if parsed.notna().mean() > 0.7:
                claim("date", c)
                break

    if "total" not in mapping:
        # numeric column with the largest sum
        best, best_sum = None, -1.0
        for c in cols:
            if c in used:
                continue
            nums = clean_numeric(df[c])
            if nums.notna().mean() > 0.7 and nums.sum() > best_sum:
                best, best_sum = c, nums.sum()
        if best:
            claim("total", best)

    if "product" not in mapping:
        # text column with moderate cardinality
        for c in cols:
            if c in used:
                continue
            s = df[c].dropna().astype(str)
            if len(s) and not s.map(_looks_numeric).mean() > 0.5:
                claim("product", c)
                break

    return mapping


# ---------------------------------------------------------------- cleaning

def clean_numeric(series: pd.Series) -> pd.Series:
    """Coerce currency-ish strings ($1,234.50, (200), 1 234,56) to floats."""
    def conv(v):
        if pd.isna(v):
            return None
        if isinstance(v, (int, float)):
            return float(v)
        s = str(v).strip()
        if not s:
            return None
        neg = s.startswith("(") and s.endswith(")")
        s = CURRENCY_RE.sub("", s).strip("()")
        if not s:
            return None
        # decide decimal separator
        if s.count(",") and s.count("."):
            s = s.replace(",", "") if s.rfind(".") > s.rfind(",") else s.replace(".", "").replace(",", ".")
        elif s.count(","):
            parts = s.split(",")
            s = s.replace(",", ".") if len(parts) == 2 and len(parts[1]) != 3 else s.replace(",", "")
        try:
            n = float(s)
            return -n if neg else n
        except ValueError:
            return None
    return series.map(conv).astype(float)


def clean_dataframe(df: pd.DataFrame, mapping: dict) -> CleanResult:
    log: list = []
    warnings: list = []
    out = df.copy()

    # normalize headers
    out.columns = [re.sub(r"\s+", " ", str(c)).strip() for c in out.columns]
    mapping = {r: re.sub(r"\s+", " ", str(c)).strip() for r, c in mapping.items()}

    # drop fully empty rows/columns
    before = len(out)
    out = out.dropna(how="all").dropna(axis=1, how="all")
    if (dropped := before - len(out)):
        log.append(f"Removed {dropped} empty row(s)")

    # trim whitespace in text cells
    for c in out.select_dtypes(include="object").columns:
        out[c] = out[c].map(lambda v: re.sub(r"\s+", " ", v).strip() if isinstance(v, str) else v)
    log.append("Trimmed extra whitespace in text fields")

    # parse dates
    if (dc := mapping.get("date")) and dc in out.columns:
        parsed = pd.to_datetime(out[dc], errors="coerce", format="mixed", dayfirst=False)
        bad = int(parsed.isna().sum() - out[dc].isna().sum())
        out[dc] = parsed
        log.append(f"Parsed '{dc}' as dates")
        if bad > 0:
            warnings.append(f"{bad} value(s) in '{dc}' could not be parsed as dates")

    # numeric conversions
    for role in ("quantity", "unit_price", "total"):
        if (c := mapping.get(role)) and c in out.columns:
            out[c] = clean_numeric(out[c])
            log.append(f"Converted '{c}' to numbers (removed currency symbols/commas)")

    # compute total if missing but qty * price available
    if "total" not in mapping and {"quantity", "unit_price"} <= mapping.keys():
        qc, pc = mapping["quantity"], mapping["unit_price"]
        out["Total"] = out[qc] * out[pc]
        mapping["total"] = "Total"
        log.append("Computed 'Total' = quantity x unit price")

    # normalize product/customer/category text casing
    for role in ("product", "customer", "category", "region"):
        if (c := mapping.get(role)) and c in out.columns:
            # normalize ALL-CAPS names, but keep short acronyms (UAE, UK, USA) as-is
            out[c] = out[c].map(
                lambda v: v.title() if isinstance(v, str) and v.isupper() and len(v) > 3 else v)

    # drop duplicate rows
    before = len(out)
    out = out.drop_duplicates().reset_index(drop=True)
    if (dupes := before - len(out)):
        log.append(f"Removed {dupes} duplicate row(s)")

    # drop rows missing the total (unusable for a sales report)
    if (tc := mapping.get("total")) and tc in out.columns:
        before = len(out)
        out = out[out[tc].notna()].reset_index(drop=True)
        if (bad := before - len(out)):
            log.append(f"Removed {bad} row(s) with missing/invalid totals")

    return CleanResult(df=out, mapping=mapping, log=log, warnings=warnings)
