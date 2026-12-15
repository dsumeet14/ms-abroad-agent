"""Merge master's-program verification results into an Excel workbook + SOP notes.

Usage:
  python build_workbook.py --dir <run_dir> --out <file.xlsx> [--today YYYY-MM-DD]
                           [--name "Applicant"] [--fx <run_dir>/fx.json] [--budget 6000000]
                           [--home-currency INR] [--sop-out <run_dir>/SOP_Notes.md]

Reads <run_dir>/programs_*.json (one array of program records per country agent),
optional <run_dir>/profile.json (applicant summary, budget, GPA conversions) and an
optional fx.json ({"as_of", "source", "rates": {"USD": 88.4}} = home units per 1 foreign unit).

Writes six tabs: How to Read, Shortlist, Deadlines, Requirements Checklist,
Costs & Funding, Not Eligible / Rejected. Every tab has a frozen header and an AutoFilter.
Deadline labels are plain text (filterable) with a matching conditional fill.
Also writes SOP_Notes.md (one section per shortlisted program).
"""
import argparse
import datetime as dt
import glob
import json
import os
import re
import sys

from urllib.parse import urlparse

from openpyxl import Workbook
from openpyxl.cell.cell import ILLEGAL_CHARACTERS_RE
from openpyxl.formatting.rule import CellIsRule, FormulaRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("--dir", default=".", help="run folder with programs_*.json")
ap.add_argument("--out", default="MS_Shortlist.xlsx")
ap.add_argument("--today", default=dt.date.today().isoformat(), help="date the labels are computed against")
ap.add_argument("--name", default=None, help="applicant name for titles (default: profile.json or 'the applicant')")
ap.add_argument("--fx", default=None, help="fx.json path (default: <dir>/fx.json if present)")
ap.add_argument("--budget", type=float, default=None, help="total budget in home currency (default: profile.json)")
ap.add_argument("--cap", type=float, default=None,
                help="hard budget cap in home currency: costlier programs move to Not Eligible (default: profile.json budget_cap_home)")
ap.add_argument("--home-currency", default=None, help="e.g. INR (default: profile.json, fx.json or none)")
ap.add_argument("--sop-out", default=None, help="SOP notes path (default: next to --out)")
A = ap.parse_args()

if hasattr(sys.stdout, "reconfigure"):  # Windows consoles can't print ₹ etc.
    sys.stdout.reconfigure(errors="replace")
RUN = A.dir.rstrip("/\\")
TODAY = dt.date.fromisoformat(A.today)


def load_json(path, default):
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    except FileNotFoundError:
        return default
    except Exception as exc:  # bad file: say so, keep going
        print(f"warning: could not read {path}: {exc}", file=sys.stderr)
        return default


profile = load_json(os.path.join(RUN, "profile.json"), {})
fx = load_json(A.fx or os.path.join(RUN, "fx.json"), {})
NAME = A.name or profile.get("name") or "the applicant"
HOME = (A.home_currency or profile.get("home_currency") or fx.get("home_currency") or "").upper()
BUDGET = A.budget if A.budget is not None else profile.get("budget_total_home")
CAP = A.cap if A.cap is not None else profile.get("budget_cap_home")
RATES = {k.upper(): float(v) for k, v in (fx.get("rates") or {}).items()}
if HOME:
    RATES.setdefault(HOME, 1.0)

# ---------------------------------------------------------------- load + dedupe
records = []
for path in sorted(glob.glob(os.path.join(RUN, "programs_*.json"))):
    data = load_json(path, [])
    if isinstance(data, dict):
        data = data.get("programs", [])
    for r in data:
        r["_file"] = os.path.basename(path)
        records.append(r)
if not records:
    sys.exit(f"no programs_*.json records found in {RUN}")


def norm(s):
    return re.sub(r"[^a-z0-9]", "", str(s or "").lower())


STATUS_ORDER = {"shortlist": 0, "not_eligible": 1, "rejected": 2}

# ---------------------------------------------------------------- helpers
LABELS = [
    # label, fill, font colour
    ("Passed", "D9D9D9", "595959"),
    ("Due ≤7 days", "FFC7CE", "9C0006"),
    ("Due ≤14 days", "FCD5B4", "974706"),
    ("Due ≤30 days", "FFEB9C", "9C5700"),
    ("Open", "C6EFCE", "006100"),
    ("Rolling / no deadline", "DDEBF7", "1F4E78"),
]
LABEL_STYLE = {name: (fill, font) for name, fill, font in LABELS}
BAND_ORDER = {"target": 0, "safer": 1, "ambitious": 2}


def num(v):
    if v is None or v == "":
        return None
    if isinstance(v, (int, float)):
        return float(v)
    s = re.sub(r"[^0-9.\-]", "", str(v))
    try:
        return float(s) if s not in ("", "-", ".") else None
    except ValueError:
        return None


def pdate(s):
    s = str(s or "").strip()
    if not s:
        return None
    try:
        return dt.date.fromisoformat(s[:10])
    except ValueError:
        return None


def label_for(d, rolling=False):
    if d is None:
        return "Rolling / no deadline", None
    left = (d - TODAY).days
    if left < 0:
        return "Passed", left
    if left <= 7:
        return "Due ≤7 days", left
    if left <= 14:
        return "Due ≤14 days", left
    if left <= 30:
        return "Due ≤30 days", left
    return "Open", left


def is_opening(dl):
    return "open" in str(dl.get("type") or "").lower() and "rolling" not in str(dl.get("type") or "").lower()


DOC_RE = re.compile(r"transcript|referee|reference|recommendation|letter|document|test score|score report", re.I)


def is_document(dl):
    """Supporting-document deadlines (transcripts, references, scores): listed, but not the application deadline."""
    return bool(DOC_RE.search(str(dl.get("type") or "")))


def domestic_only(dl):
    """Deadlines for home/domestic/EU applicants only: not the international applicant's deadline."""
    a = str(dl.get("applies_to") or "").lower()
    if "not this applicant" in a:
        return True
    if re.search(r"international|non-eu|non-eea|all applicants", a):
        return False
    return bool(re.search(r"domestic|citizen|permanent resident|resident|\beea\b|\beu\b|home student", a))


def deadlines_of(r):
    out = []
    for dl in r.get("deadlines") or []:
        d = pdate(dl.get("date"))
        out.append(dict(dl, _date=d))
    return out


def is_rolling(dl):
    return bool(dl.get("rolling")) or "rolling" in str(dl.get("type") or "").lower()


def listable(dl):
    """Dated entries and explicit rolling entries. An undated, non-rolling entry means 'not published': not a deadline."""
    return dl["_date"] is not None or is_rolling(dl)


def next_deadline(r):
    """Earliest upcoming closing deadline relevant to an international applicant."""
    dls = [d for d in deadlines_of(r) if not is_opening(d) and not domestic_only(d) and not is_document(d) and listable(d)]
    upcoming = sorted([d for d in dls if d["_date"] and d["_date"] >= TODAY], key=lambda d: d["_date"])
    if upcoming:
        d = upcoming[0]
        lab, left = label_for(d["_date"])
        return d, lab, left
    if any(is_rolling(d) for d in dls) or not any(d["_date"] for d in dls):
        d = next((d for d in dls if is_rolling(d)), None)
        return d, "Rolling / no deadline", None
    last = max(dls, key=lambda d: d["_date"])
    lab, left = label_for(last["_date"])
    return last, lab, left


def final_deadline(r):
    dls = [d for d in deadlines_of(r) if d["_date"] and not is_opening(d) and not domestic_only(d) and not is_document(d)]
    return max((d["_date"] for d in dls), default=None)


def opening_date(r):
    ds = [d["_date"] for d in deadlines_of(r) if is_opening(d) and d["_date"]]
    return min(ds) if ds else None


def costs(r):
    months = num(r.get("length_months"))
    # Per-year costs are usually per *academic* year (9-month I-20 estimates), so 3 semesters = 1.5 years
    # even though they span ~16 calendar months. Agents give cost_years; otherwise fall back to months/12.
    years = num(r.get("cost_years")) or (months / 12 if months else None)
    tpy = num(r.get("tuition_per_year"))
    ttot = num(r.get("tuition_total"))
    if ttot is None and tpy is not None and years:
        ttot = tpy * years
    lpy = num(r.get("living_per_year"))
    ltot = lpy * years if (lpy is not None and years) else None
    fees = num(r.get("other_fees_per_year"))
    ftot = fees * years if (fees is not None and years) else None
    parts = [x for x in (ttot, ltot, ftot) if x is not None]
    total = sum(parts) if (ttot is not None and ltot is not None) else None
    cur = str(r.get("tuition_currency") or "").upper()
    rate = RATES.get(cur)
    home = round(total * rate) if (total is not None and rate) else None
    total = round(total) if total is not None else None
    if home is None or BUDGET in (None, ""):
        within = "Unknown"
    elif home <= float(BUDGET):
        within = "Yes"
    else:
        within = f"No: over by {fmt_money(home - float(BUDGET), HOME)}"
    return dict(months=months, tpy=tpy, ttot=ttot, lpy=lpy, ltot=ltot, fees=fees, ftot=ftot,
                total=total, cur=cur, rate=rate, home=home, within=within)


def fmt_money(v, cur):
    if v is None:
        return ""
    if cur == "INR":
        lakh = v / 100000
        return f"₹{lakh:,.1f} lakh"
    return f"{cur} {v:,.0f}"


def txt(v):
    if v is None:
        return ""
    if isinstance(v, (list, tuple)):
        return "; ".join(txt(x) for x in v)
    if isinstance(v, dict):
        return "; ".join(f"{k}: {txt(x)}" for k, x in v.items())
    return str(v)


# ---------------------------------------------------------------- fit-score scale
# The schema asks for 0-100. If every score in one agent's file is <= 10, that agent used 0-10: rescale and say so.
by_file = {}
for r in records:
    by_file.setdefault(r["_file"], []).append(r)
for fname, rs in by_file.items():
    scores = [num(r.get("fit_score")) for r in rs if num(r.get("fit_score")) is not None]
    if scores and max(scores) <= 10:
        print(f"note: {fname} uses a 0-10 fit scale; rescaled to 0-100")
        for r in rs:
            if num(r.get("fit_score")) is not None:
                r["fit_score"] = num(r.get("fit_score")) * 10

# ---------------------------------------------------------------- dedupe
# The same program reported twice (e.g. a second pass): keep the best status, then the higher fit score.
best = {}
for r in records:
    st = str(r.get("status") or "rejected").lower().replace("-", "_").replace(" ", "_")
    r["status"] = st if st in STATUS_ORDER else "rejected"
    key = norm(r.get("university")) + "|" + norm(r.get("program"))
    rank = (STATUS_ORDER[r["status"]], -(num(r.get("fit_score")) or 0))
    if key not in best or rank < best[key][0]:
        best[key] = (rank, r)
records = [r for _, r in best.values()]
print(f"records: {len(records)} unique")

# ---------------------------------------------------------------- hard cap (one rule, one set of FX rates, for every country)
for r in records:
    r["_cost"] = costs(r)
    home = r["_cost"]["home"]
    if CAP not in (None, "") and home is not None:
        if r["status"] == "shortlist" and home > float(CAP):
            r["status"] = "not_eligible"
            months = r["_cost"]["months"]
            r["reject_reason"] = (f"Budget: estimated total {fmt_money(home, HOME)} for {months:g} months (tuition + living + fees, "
                                  f"before any funding) is above the hard cap of {fmt_money(float(CAP), HOME)}.")
            print(f"cap: {r.get('university')} moved to Not Eligible ({fmt_money(home, HOME)})")
        elif r["status"] != "shortlist" and "budget" in str(r.get("reject_reason") or "").lower() and home <= float(CAP):
            print(f"warning: {r.get('university')} was dropped for budget but costs {fmt_money(home, HOME)} here; re-check")

# ---------------------------------------------------------------- order
short = [r for r in records if r["status"] == "shortlist"]
for r in short:
    r["_next"], r["_label"], r["_left"] = next_deadline(r)
short.sort(key=lambda r: (
    r["_label"] == "Passed",
    -(num(r.get("fit_score")) or 0),
    BAND_ORDER.get(str(r.get("band") or "").lower(), 3),
    str(r.get("university") or "").lower(),
))
for i, r in enumerate(short, 1):
    r["_rank"] = i
dropped = [r for r in records if r["status"] != "shortlist"]
print(f"shortlist {len(short)} | not eligible {sum(r['status']=='not_eligible' for r in dropped)} | rejected {sum(r['status']=='rejected' for r in dropped)}")

# ---------------------------------------------------------------- styles
FONT = "Arial"
HDR_FILL = PatternFill("solid", fgColor="1F3864")
HDR_FONT = Font(name=FONT, bold=True, color="FFFFFF", size=10)
BODY = Font(name=FONT, size=10)
BOLD = Font(name=FONT, size=10, bold=True)
LINK = Font(name=FONT, size=10, color="0563C1", underline="single")
WRAP = Alignment(wrap_text=True, vertical="top")
CENTER = Alignment(wrap_text=True, vertical="top", horizontal="center")
THIN = Side(style="thin", color="D9D9D9")
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
DATE_FMT = "dd mmm yyyy"
if HOME == "INR":  # Indian digit grouping: 12,34,56,789
    HOME_FMT = '[>=10000000]##\\,##\\,##\\,##0;[>=100000]##\\,##\\,##0;##,##0'
else:
    HOME_FMT = "#,##0"
MONEY_FMT = "#,##0"


def sheet(wb, title, cols, first=False):
    ws = wb.active if first else wb.create_sheet(title)
    ws.title = title
    ws.append([c for c, _ in cols])
    for i, (c, w) in enumerate(cols, 1):
        cell = ws.cell(row=1, column=i)
        cell.fill, cell.font = HDR_FILL, HDR_FONT
        cell.alignment = Alignment(wrap_text=True, vertical="center", horizontal="center")
        cell.border = BORDER
        ws.column_dimensions[get_column_letter(i)].width = w
    ws.row_dimensions[1].height = 30
    return ws


def clean(v):
    """Web-sourced text: drop characters Excel's XML can't hold."""
    return ILLEGAL_CHARACTERS_RE.sub("", v) if isinstance(v, str) else v


def append_safe(ws, values):
    """Append a row of *data*: text that starts with '=' stays text, never a formula."""
    ws.append([clean(v) for v in values])
    for c in ws[ws.max_row]:
        if c.data_type == "f":
            c.data_type = "s"


def safe_url(u):
    u = str(u or "").strip()
    if re.search(r"[\x00-\x20\x7f]", u):
        return None
    p = urlparse(u)
    return u if p.scheme in ("http", "https") and p.netloc else None


def put(ws, row, values, height=None, link_cols=(), center_cols=(), fmt=None):
    append_safe(ws, values)
    for col in range(1, len(values) + 1):
        c = ws.cell(row=row, column=col)
        c.font, c.border = BODY, BORDER
        c.alignment = CENTER if col in center_cols else WRAP
        if fmt and col in fmt and c.value not in (None, ""):
            c.number_format = fmt[col]
    for col in link_cols:
        c = ws.cell(row=row, column=col)
        url = safe_url(c.value)
        if url:
            c.hyperlink = url
            c.font = LINK
    if height:  # fit the row to its longest wrapped cell, capped at `height`
        lines = 1
        for col in range(1, len(values) + 1):
            v = ws.cell(row=row, column=col).value
            if isinstance(v, str) and v:
                width = ws.column_dimensions[get_column_letter(col)].width or 10
                lines = max(lines, sum(-(-len(part) // max(int(width * 1.15), 1)) or 1 for part in v.split("\n")))
        ws.row_dimensions[row].height = min(height, 14 * lines + 4)


def finish(ws, ncols, nrows, freeze="B2"):
    ws.freeze_panes = freeze
    ws.auto_filter.ref = f"A1:{get_column_letter(ncols)}{max(nrows + 1, 2)}"


def label_fill(ws, label_col, cols, last_row):
    """Conditional fill keyed on the label text, applied to `cols` (letters)."""
    if last_row < 2:
        return
    for name, fill, font in LABELS:
        rule = FormulaRule(
            formula=[f'${label_col}2="{name}"'],
            fill=PatternFill("solid", fgColor=fill, bgColor=fill),
            font=Font(color=font, bold=(name != "Passed")),
        )
        for c in cols:
            ws.conditional_formatting.add(f"{c}2:{c}{last_row}", rule)


wb = Workbook()

# ---------------------------------------------------------------- Shortlist
SC = [("Rank", 6), ("Band", 11), ("University", 24), ("Program", 28), ("Country", 11), ("City", 12),
      ("Next deadline", 12), ("Deadline type", 14), ("Label", 14), ("Days left", 8), ("Final deadline", 12),
      ("Application opens", 12), ("Type", 13), ("Length (months)", 9), ("STEM (US)", 12), ("GRE", 12),
      ("English minimum", 26), ("Meets English?", 9), ("Minimum GPA", 18), ("Application fee", 12),
      (f"Est. total cost ({HOME or 'home'})", 15), ("Within budget?", 14), ("Funding for master's", 12),
      ("Fit score", 7), ("Why this band", 40), ("Band basis", 18), ("Why it fits", 40),
      ("Post-study work", 28), ("Official page", 40), ("Checked on", 11), ("Notes", 40)]
ws = sheet(wb, "Shortlist", SC, first=True)
for i, r in enumerate(short, 2):
    c = r["_cost"]
    nd = r["_next"] or {}
    put(ws, i, [
        r["_rank"], r.get("band"), r.get("university"), r.get("program"), r.get("country"), r.get("city"),
        nd.get("_date"), nd.get("type") or ("Rolling" if r["_label"].startswith("Rolling") else ""),
        r["_label"], r["_left"], final_deadline(r), opening_date(r),
        r.get("program_type"), num(r.get("length_months")), r.get("stem_designated"),
        r.get("gre"), r.get("english_min"), r.get("english_meets"), r.get("min_gpa"), r.get("app_fee"),
        c["home"], c["within"], r.get("funding_for_masters"), num(r.get("fit_score")),
        r.get("band_reason"), r.get("band_basis"), r.get("fit_reason"), r.get("post_study_work"),
        r.get("official_url"), pdate(r.get("checked_on")), txt(r.get("notes")),
    ], height=75, link_cols=(29,), center_cols=(1, 2, 9, 10, 14, 18, 24),
        fmt={7: DATE_FMT, 11: DATE_FMT, 12: DATE_FMT, 21: HOME_FMT, 30: DATE_FMT})
last = len(short) + 1
finish(ws, len(SC), len(short), freeze="E2")
label_fill(ws, "I", ["G", "I", "J"], last)
if last >= 2:
    for band, fill in (("Ambitious", "F4CCCC"), ("Target", "FFF2CC"), ("Safer", "D9EAD3")):
        ws.conditional_formatting.add(f"B2:B{last}", CellIsRule(operator="equal", formula=[f'"{band}"'],
                                                                 fill=PatternFill("solid", fgColor=fill, bgColor=fill)))

# ---------------------------------------------------------------- Deadlines
DC = [("Date", 12), ("Label", 16), ("Days left", 8), ("University", 26), ("Program", 30), ("Country", 11),
      ("Deadline type", 18), ("Applies to", 18), ("Time / time zone", 14), ("Band", 10), ("Rank", 6),
      ("Note", 44), ("Official source", 42), ("Checked on", 11)]
ws = sheet(wb, "Deadlines", DC)
rows = []
for r in short:
    shown = [d for d in deadlines_of(r) if not is_opening(d) and listable(d) and not domestic_only(d)]
    for d in shown:
        lab, left = label_for(d["_date"])
        rows.append((d["_date"] or dt.date.max, r, d, lab, left))
    if not shown:  # nothing dated or rolling: one row so the program still appears, labelled honestly
        d = {"type": "Not published", "_date": None, "note": "No application deadline published on the official pages; check with the admissions office."}
        rows.append((dt.date.max, r, d, "Rolling / no deadline", None))
rows.sort(key=lambda x: (x[0], x[1]["_rank"]))
for i, (_, r, d, lab, left) in enumerate(rows, 2):
    note = txt(d.get("note"))
    put(ws, i, [
        d["_date"], lab, left, r.get("university"), r.get("program"), r.get("country"),
        d.get("type"), d.get("applies_to"), d.get("time_tz") or "Not published", r.get("band"), r["_rank"],
        note, d.get("source_url") or r.get("official_url"), pdate(r.get("checked_on")),
    ], height=45, link_cols=(13,), center_cols=(2, 3, 10, 11), fmt={1: DATE_FMT, 14: DATE_FMT})
finish(ws, len(DC), len(rows), freeze="D2")
label_fill(ws, "B", ["A", "B", "C"], len(rows) + 1)

# ---------------------------------------------------------------- Requirements Checklist
RQ = [("Rank", 6), ("University", 24), ("Program", 26), ("Stage", 15), ("Requirement", 22), ("Details", 60),
      ("Ready", 8), ("Submitted", 10), ("Your notes", 30), ("Official source", 40)]
ws = sheet(wb, "Requirements Checklist", RQ)
req_rows = []
for r in short:
    url = r.get("official_url")
    items = [
        ("Application", "Online application + fee", f"Fee: {r.get('app_fee') or 'Not published'}. Waiver: {r.get('fee_waiver') or 'Not published'}"),
        ("Application", "Statement of purpose / essays", f"{r.get('sop') or 'Not published'}. Prompt: {r.get('sop_prompt') or 'Not published'}"),
        ("Application", "Letters of recommendation", r.get("lors") or "Not published"),
        ("Application", "CV / résumé", r.get("cv_requirement") or "Check the application form (almost always requested)"),
        ("Application", "Transcripts", r.get("transcripts") or "Not published"),
        ("Application", "Credential evaluation", r.get("credential_eval") or "Not published"),
        ("Application", "GRE / GMAT", f"{r.get('gre') or 'Not published'}. {r.get('gre_detail') or ''}".strip()),
        ("Application", "English test", f"{r.get('english_min') or 'Not published'}. You meet it: {r.get('english_meets') or 'Check'}"),
    ]
    if r.get("portfolio") and str(r.get("portfolio")).lower() not in ("not required", "no"):
        items.append(("Application", "Portfolio / writing sample", r.get("portfolio")))
    if r.get("other_requirements"):
        items.append(("Application", "Other", txt(r.get("other_requirements"))))
    for cs in r.get("country_specific") or []:
        if isinstance(cs, dict):
            items.append((cs.get("stage") or "Country-specific", cs.get("item") or "", txt(cs.get("detail"))))
        else:
            items.append(("Country-specific", txt(cs), ""))
    for stage, req, det in items:
        req_rows.append([r["_rank"], r.get("university"), r.get("program"), stage, req, det, "☐", "☐", "", url])
for i, row in enumerate(req_rows, 2):
    put(ws, i, row, height=42, link_cols=(10,), center_cols=(1, 7, 8))
n = len(req_rows) + 1
finish(ws, len(RQ), len(req_rows), freeze="D2")
if req_rows:
    dv = DataValidation(type="list", formula1='"☐,☑"', allow_blank=True)
    dv.prompt, dv.promptTitle = "Pick ☑ when done", "Tick"
    ws.add_data_validation(dv)
    dv.add(f"G2:H{n}")
    ws.conditional_formatting.add(f"G2:H{n}", CellIsRule(operator="equal", formula=['"☑"'],
                                                         fill=PatternFill("solid", fgColor="C6EFCE", bgColor="C6EFCE"),
                                                         font=Font(color="006100", bold=True)))
    for c in ("G", "H"):
        for row in range(2, n + 1):
            ws[f"{c}{row}"].font = Font(name="Segoe UI Symbol", size=12)

# ---------------------------------------------------------------- Costs & Funding
home_hdr = HOME or "home currency"
CC = [("Rank", 6), ("University", 24), ("Program", 26), ("Country", 11), ("Currency", 8),
      ("Tuition / year", 12), ("Length (months)", 9), ("Tuition total", 12), ("Living / year", 12),
      ("Living total", 12), ("Other fees total", 11), ("Est. total (local)", 13), ("FX rate", 8),
      (f"Est. total ({home_hdr})", 15), ("Within budget?", 16), ("Application fee", 12), ("Fee waiver", 22),
      ("Other costs", 34), ("Funding (official wording)", 48), ("Funding for master's", 11),
      ("Tuition basis", 34), ("Tuition source", 36), ("Living basis", 30), ("Living source", 36), ("Checked on", 11)]
ws = sheet(wb, "Costs & Funding", CC)
for i, r in enumerate(short, 2):
    c = r["_cost"]
    put(ws, i, [
        r["_rank"], r.get("university"), r.get("program"), r.get("country"), c["cur"],
        c["tpy"], c["months"], c["ttot"], c["lpy"], c["ltot"], c["ftot"], c["total"], c["rate"],
        c["home"], c["within"], r.get("app_fee"), r.get("fee_waiver"), txt(r.get("other_costs")),
        txt(r.get("funding")), r.get("funding_for_masters"), r.get("tuition_basis"),
        r.get("tuition_url") or r.get("official_url"), r.get("living_basis"), r.get("living_url"),
        pdate(r.get("checked_on")),
    ], height=60, link_cols=(22, 24), center_cols=(1, 5, 7, 20),
        fmt={6: MONEY_FMT, 8: MONEY_FMT, 9: MONEY_FMT, 10: MONEY_FMT, 11: MONEY_FMT, 12: MONEY_FMT,
             13: "0.00", 14: HOME_FMT, 25: DATE_FMT})
finish(ws, len(CC), len(short), freeze="D2")
if len(short):
    ws.conditional_formatting.add(f"O2:O{len(short)+1}", FormulaRule(formula=['LEFT($O2,2)="No"'],
                                  fill=PatternFill("solid", fgColor="FFC7CE", bgColor="FFC7CE")))
    ws.conditional_formatting.add(f"O2:O{len(short)+1}", CellIsRule(operator="equal", formula=['"Yes"'],
                                  fill=PatternFill("solid", fgColor="C6EFCE", bgColor="C6EFCE")))

# ---------------------------------------------------------------- Not Eligible / Rejected
NC = [("University", 24), ("Program", 28), ("Country", 11), ("Status", 12), ("Reason", 60),
      ("Key requirement / detail", 46), ("Official page", 42), ("Checked on", 11)]
ws = sheet(wb, "Not Eligible - Rejected", NC)
dropped.sort(key=lambda r: (r["status"], str(r.get("country")), str(r.get("university")).lower()))
for i, r in enumerate(dropped, 2):
    detail = "; ".join(x for x in (
        f"English: {r['english_min']}" if r.get("english_min") else "",
        f"Min GPA: {r['min_gpa']}" if r.get("min_gpa") else "",
        f"GRE: {r['gre']}" if r.get("gre") else "",
        txt(r.get("notes")),
    ) if x)
    put(ws, i, [r.get("university"), r.get("program"), r.get("country"),
                "Not eligible" if r["status"] == "not_eligible" else "Rejected",
                r.get("reject_reason"), detail, r.get("official_url"), pdate(r.get("checked_on"))],
        height=48, link_cols=(7,), center_cols=(4,), fmt={8: DATE_FMT})
finish(ws, len(NC), len(dropped), freeze="C2")

# ---------------------------------------------------------------- How to Read
ws = sheet(wb, "How to Read", [("Item", 28), ("What it means", 120)])
fx_line = (f"{', '.join(f'1 {k} = {v:g} {HOME}' for k, v in sorted(RATES.items()) if k != HOME)}"
           f" (as of {fx.get('as_of', 'unknown date')}, source: {fx.get('source', 'not stated')})") if len(RATES) > 1 else \
    "No exchange rates supplied, so costs are shown in local currency only."
how = [
    ("Shortlist for", f"{NAME}{' · ' + profile['intake'] if profile.get('intake') else ''}. Labels computed on {TODAY.strftime('%d %b %Y')}."),
    ("Applicant summary", txt(profile.get("summary")) or "See the brief used for this run."),
    ("GPA", "; ".join([txt(profile.get("gpa"))] + list(profile.get("gpa_conversions") or [])) or "Not supplied"),
    ("Tests", txt(profile.get("tests")) or "Not supplied"),
    ("Budget", (fmt_money(float(BUDGET), HOME) + " for the whole program (tuition + living)" if BUDGET not in (None, "") else "Not supplied")
     + (f"; hard cap {fmt_money(float(CAP), HOME)} (costlier programs are on Not Eligible)" if CAP not in (None, "") else "")),
    ("Exchange rates", fx_line),
    ("", ""),
    ("TABS", ""),
    ("Shortlist", "Verified programs, ranked: open deadlines first, then Fit score, then Target before Safer before Ambitious."),
    ("Deadlines", "Every deadline of every shortlisted program, sorted by date. Priority, final, funding and international deadlines are separate rows."),
    ("Requirements Checklist", "One row per document or step per program. Use the Ready and Submitted columns (☐ → ☑) to track progress; filter by Rank or University."),
    ("Costs & Funding", "Tuition, living cost and fees for the whole program, converted to your currency, plus what the university says about funding for master's students."),
    ("Not Eligible - Rejected", "Programs that were checked and dropped, with the reason (hard requirement not met, budget, intake not offered, poor fit)."),
    ("", ""),
    ("DEADLINE LABELS", f"Computed on {TODAY.strftime('%d %b %Y')}. They don't update by themselves: re-run the builder to refresh."),
]
how += [(name, rule) for name, rule in (
    ("Passed", "The deadline is before the build date."),
    ("Due ≤7 days", "0–7 days left: act now."),
    ("Due ≤14 days", "8–14 days left."),
    ("Due ≤30 days", "15–30 days left."),
    ("Open", "More than 30 days left."),
    ("Rolling / no deadline", "Rolling admission, or the official page publishes no date. Apply early: rolling programs fill up."),
)]
how += [
    ("", ""),
    ("COLUMNS", ""),
    ("Next deadline", "The earliest upcoming deadline that applies to international applicants, including priority and funding deadlines. Missing it may still leave a later final deadline: see the Deadlines tab."),
    ("Days left", "Days from the build date to the deadline (negative = days since it passed). Deadlines often fall at a US/European time: submit at least a day early."),
    ("Band", "Ambitious / Target / Safer, a judgment based on official class profiles where they exist, otherwise official minimums. Never a percentage. 'Anecdotal' means forum data, not official."),
    ("Fit score", "0–100: how well curriculum, program type, length, cost and funding match what you asked for. A judgment, explained in 'Why it fits'."),
    ("Meets English?", "Yes = your score meets every published minimum (overall and per section). Check = minimum not published or no score yet."),
    ("Est. total cost", "Tuition + living + mandatory fees for the program's length, BEFORE any scholarship, TA/RA or tuition award (see Costs & Funding for what the university offers). Living costs are the university's or government's own estimate. Germany's blocked account is living money you deposit up front, not an extra cost."),
    ("Not published", "The official page does not state this. Ask the admissions office or check again later. Nothing in this workbook is guessed."),
    ("Checked on", "When the official page was read. Admissions pages change, so re-check every date and fee before you apply."),
    ("", ""),
    ("GUARDRAILS", "This workbook was built from public official pages only. Nothing was applied for, no accounts were created, no fees paid and nobody was contacted. All submissions are yours to make."),
]
for i, (k, v) in enumerate(how, 2):
    append_safe(ws, [k, v])
    a, b = ws.cell(row=i, column=1), ws.cell(row=i, column=2)
    a.font = BOLD if (k.isupper() or k in LABEL_STYLE or i == 2) else BODY
    b.font, a.alignment, b.alignment = BODY, WRAP, WRAP
    if k in LABEL_STYLE:
        fill, font = LABEL_STYLE[k]
        a.fill = PatternFill("solid", fgColor=fill)
        a.font = Font(name=FONT, size=10, bold=True, color=font)
finish(ws, 2, len(how), freeze="A2")

wb.move_sheet("How to Read", offset=-(len(wb.sheetnames) - 1))
wb.active = 1
wb.save(A.out)
print("saved", A.out)

# ---------------------------------------------------------------- SOP notes
sop_path = A.sop_out or os.path.join(os.path.dirname(os.path.abspath(A.out)), "SOP_Notes.md")
lines = [
    f"# SOP notes: {NAME}",
    "",
    f"Built {TODAY.isoformat()} from the official program pages listed below. These are **drafting notes**, not a finished SOP.",
    "Strengths and gaps come only from your CV and your own answers; nothing about your history is invented.",
    "Re-read each prompt on the official page before you write: prompts change between cycles.",
    "",
]
for r in short:
    nd = r["_next"] or {}
    when = nd.get("_date").strftime("%d %b %Y") if nd.get("_date") else "Rolling / not published"
    lines += [
        f"## {r['_rank']}. {r.get('university')} · {r.get('program')} ({r.get('band') or 'no band'})",
        "",
        f"- **Official page:** {r.get('official_url') or 'n/a'} (checked {r.get('checked_on') or 'n/a'})",
        f"- **Next deadline:** {when} ({r['_label']})",
        f"- **What they ask for:** {r.get('sop') or 'Not published'}",
        f"- **Prompt:** {r.get('sop_prompt') or 'Not published'}",
        f"- **What the program emphasises:** {r.get('sop_emphasis') or 'Not published'}",
        f"- **Lead with (from your CV):** {r.get('cv_strengths') or '-'}",
        f"- **Gaps to address honestly:** {r.get('cv_gaps') or '-'}",
        "",
    ]
with open(sop_path, "w", encoding="utf-8") as fh:
    fh.write("\n".join(lines))
print("saved", sop_path)
