"""Shared, standard-library-only logic for build_workbook.py and build_ics.py.

Both builders call prepare() so the workbook and the calendar always agree on
which programs are shortlisted (including the hard budget cap), which deadlines
apply to the applicant, and how each deadline is labelled.
"""
import datetime as dt
import glob
import json
import os
import re
import sys

STATUS_ORDER = {"shortlist": 0, "not_eligible": 1, "rejected": 2}
BAND_ORDER = {"target": 0, "safer": 1, "ambitious": 2}
LABELS = [
    # label, fill, font colour (shared vocabulary with the sibling career skills)
    ("Passed", "D9D9D9", "595959"),
    ("Due ≤7 days", "FFC7CE", "9C0006"),
    ("Due ≤14 days", "FCD5B4", "974706"),
    ("Due ≤30 days", "FFEB9C", "9C5700"),
    ("Open", "C6EFCE", "006100"),
    ("Rolling / no deadline", "DDEBF7", "1F4E78"),
]
LABEL_STYLE = {name: (fill, font) for name, fill, font in LABELS}
DOC_RE = re.compile(r"transcript|referee|reference|recommendation|letter|document|test score|score report", re.I)


# ---------------------------------------------------------------- small helpers
def load_json(path, default):
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    except FileNotFoundError:
        return default
    except Exception as exc:  # bad file: say so, keep going
        print(f"warning: could not read {path}: {exc}", file=sys.stderr)
        return default


def norm(s):
    return re.sub(r"[^a-z0-9]", "", str(s or "").lower())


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


def txt(v):
    if v is None:
        return ""
    if isinstance(v, (list, tuple)):
        return "; ".join(txt(x) for x in v)
    if isinstance(v, dict):
        return "; ".join(f"{k}: {txt(x)}" for k, x in v.items())
    return str(v)


def fmt_money(v, cur):
    if v is None:
        return ""
    if cur == "INR":
        return f"₹{v / 100000:,.1f} lakh"
    return f"{cur} {v:,.0f}".strip()


# ---------------------------------------------------------------- deadlines
def label_for(d, today):
    if d is None:
        return "Rolling / no deadline", None
    left = (d - today).days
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
    t = str(dl.get("type") or "").lower()
    return "open" in t and "rolling" not in t


def is_document(dl):
    """Supporting-document deadlines (transcripts, references, scores): listed, but not the application deadline."""
    return bool(DOC_RE.search(str(dl.get("type") or "")))


def is_rolling(dl):
    return bool(dl.get("rolling")) or "rolling" in str(dl.get("type") or "").lower()


def domestic_only(dl):
    """Deadlines for home/domestic/EU applicants only: not the international applicant's deadline."""
    a = str(dl.get("applies_to") or "").lower()
    if "not this applicant" in a:
        return True
    if re.search(r"international|non-eu|non-eea|all applicants", a):
        return False
    return bool(re.search(r"domestic|citizen|permanent resident|resident|\beea\b|\beu\b|home student", a))


def deadlines_of(r):
    return [dict(dl, _date=pdate(dl.get("date"))) for dl in r.get("deadlines") or []]


def listable(dl):
    """Dated entries and explicit rolling entries. An undated, non-rolling entry means 'not published': not a deadline."""
    return dl["_date"] is not None or is_rolling(dl)


def applicant_deadlines(r):
    """Every deadline that concerns the (international) applicant: dated or rolling, not domestic-only."""
    return [d for d in deadlines_of(r) if listable(d) and not domestic_only(d)]


def next_deadline(r, today):
    """Earliest upcoming application deadline for the applicant -> (deadline, label, days_left)."""
    dls = [d for d in applicant_deadlines(r) if not is_opening(d) and not is_document(d)]
    upcoming = sorted([d for d in dls if d["_date"] and d["_date"] >= today], key=lambda d: d["_date"])
    if upcoming:
        lab, left = label_for(upcoming[0]["_date"], today)
        return upcoming[0], lab, left
    if any(is_rolling(d) for d in dls) or not any(d["_date"] for d in dls):
        return next((d for d in dls if is_rolling(d)), None), "Rolling / no deadline", None
    last = max((d for d in dls if d["_date"]), key=lambda d: d["_date"])
    lab, left = label_for(last["_date"], today)
    return last, lab, left


def final_deadline(r):
    ds = [d["_date"] for d in applicant_deadlines(r) if d["_date"] and not is_opening(d) and not is_document(d)]
    return max(ds, default=None)


def opening_date(r):
    ds = [d["_date"] for d in applicant_deadlines(r) if is_opening(d) and d["_date"]]
    return min(ds, default=None)


# ---------------------------------------------------------------- costs
def costs(r, rates, budget, home_cur):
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
    total = sum(x for x in (ttot, ltot, ftot) if x is not None) if (ttot is not None and ltot is not None) else None
    cur = str(r.get("tuition_currency") or "").upper()
    rate = rates.get(cur)
    home = round(total * rate) if (total is not None and rate) else None
    total = round(total) if total is not None else None
    if home is None or budget in (None, ""):
        within = "Unknown"
    elif home <= float(budget):
        within = "Yes"
    else:
        within = f"No: over by {fmt_money(home - float(budget), home_cur)}"
    return dict(months=months, years=years, tpy=tpy, ttot=ttot, lpy=lpy, ltot=ltot, fees=fees, ftot=ftot,
                total=total, cur=cur, rate=rate, home=home, within=within)


# ---------------------------------------------------------------- the whole preparation step
class Run:
    """Loaded, cleaned and ranked records for one run folder."""


def prepare(run_dir, today, fx_path=None, home_currency=None, budget=None, cap=None, name=None, log=print):
    run = Run()
    run.dir, run.today = run_dir, today
    run.profile = load_json(os.path.join(run_dir, "profile.json"), {})
    run.fx = load_json(fx_path or os.path.join(run_dir, "fx.json"), {})
    p, fx = run.profile, run.fx
    run.name = name or p.get("name") or "the applicant"
    run.home = (home_currency or p.get("home_currency") or fx.get("home_currency") or "").upper()
    run.budget = budget if budget is not None else p.get("budget_total_home")
    run.cap = cap if cap is not None else p.get("budget_cap_home")
    run.rates = {k.upper(): float(v) for k, v in (fx.get("rates") or {}).items()}
    if run.home:
        run.rates.setdefault(run.home, 1.0)

    records = []
    for path in sorted(glob.glob(os.path.join(run_dir, "programs_*.json"))):
        data = load_json(path, [])
        if isinstance(data, dict):
            data = data.get("programs", [])
        for r in data:
            r["_file"] = os.path.basename(path)
            records.append(r)
    if not records:
        sys.exit(f"no programs_*.json records found in {run_dir}")

    # The schema asks for fit 0-100. If every score in one agent's file is <= 10, that agent used 0-10.
    by_file = {}
    for r in records:
        by_file.setdefault(r["_file"], []).append(r)
    for fname, rs in by_file.items():
        scores = [num(r.get("fit_score")) for r in rs if num(r.get("fit_score")) is not None]
        if scores and max(scores) <= 10:
            log(f"note: {fname} uses a 0-10 fit scale; rescaled to 0-100")
            for r in rs:
                if num(r.get("fit_score")) is not None:
                    r["fit_score"] = num(r.get("fit_score")) * 10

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
    log(f"records: {len(records)} unique")

    # Hard budget cap: one rule and one set of exchange rates for every country.
    for r in records:
        r["_cost"] = c = costs(r, run.rates, run.budget, run.home)
        if run.cap in (None, "") or c["home"] is None:
            continue
        if r["status"] == "shortlist" and c["home"] > float(run.cap):
            r["status"] = "not_eligible"
            span = f"{c['months']:g} months" if c["months"] else "the program"
            r["reject_reason"] = (f"Budget: estimated total {fmt_money(c['home'], run.home)} for {span} (tuition + living + fees, "
                                  f"before any funding) is above the hard cap of {fmt_money(float(run.cap), run.home)}.")
            log(f"cap: {r.get('university')} moved to Not Eligible ({fmt_money(c['home'], run.home)})")
        elif r["status"] != "shortlist" and "budget" in str(r.get("reject_reason") or "").lower() and c["home"] <= float(run.cap):
            log(f"warning: {r.get('university')} was dropped for budget but costs {fmt_money(c['home'], run.home)} here; re-check")

    short = [r for r in records if r["status"] == "shortlist"]
    for r in short:
        r["_next"], r["_label"], r["_left"] = next_deadline(r, today)
    short.sort(key=lambda r: (
        r["_label"] == "Passed",
        -(num(r.get("fit_score")) or 0),
        BAND_ORDER.get(str(r.get("band") or "").lower(), 3),
        str(r.get("university") or "").lower(),
    ))
    for i, r in enumerate(short, 1):
        r["_rank"] = i
    run.records, run.short = records, short
    run.dropped = [r for r in records if r["status"] != "shortlist"]
    log(f"shortlist {len(short)} | not eligible {sum(r['status'] == 'not_eligible' for r in run.dropped)} "
        f"| rejected {sum(r['status'] == 'rejected' for r in run.dropped)}")
    return run
