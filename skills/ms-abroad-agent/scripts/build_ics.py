"""Write a deadline calendar (.ics) from master's-program verification results.

Standard library only, so it runs anywhere Python 3.8+ runs.

Usage:
  python build_ics.py --dir <run_dir> --out deadlines.ics [--today YYYY-MM-DD]
                      [--include-passed] [--include-dropped] [--alarms 14,7,1]

Reads <run_dir>/programs_*.json. One all-day event per dated deadline of every
shortlisted program (and one per "Application opens" date), each with the
official URL and reminders. Deadlines before --today are skipped unless
--include-passed is given. Import the file into Google Calendar, Outlook or
Apple Calendar.
"""
import argparse
import datetime as dt
import glob
import hashlib
import json
import os
import re
import sys
from urllib.parse import urlparse

ap =argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("--dir", default=".")
ap.add_argument("--out", default="deadlines.ics")
ap.add_argument("--today", default=dt.date.today().isoformat())
ap.add_argument("--include-passed", action="store_true", help="also write deadlines that have passed")
ap.add_argument("--include-dropped", action="store_true", help="also write not-eligible / rejected programs")
ap.add_argument("--alarms", default="14,7,1", help="reminder days before each deadline, comma-separated ('' for none)")
A = ap.parse_args()

if hasattr(sys.stdout, "reconfigure"):  # Windows consoles can't print every character
    sys.stdout.reconfigure(errors="replace")
TODAY = dt.date.fromisoformat(A.today)
ALARMS = [int(x) for x in A.alarms.split(",") if x.strip()]
PRODID = "-//ms-abroad-agent//deadlines//EN"


def esc(s):
    """Escape TEXT values (RFC 5545 §3.3.11)."""
    s = str(s or "")
    s = s.replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,")
    return s.replace("\r\n", "\\n").replace("\n", "\\n")


def fold(line):
    """Fold lines longer than 75 octets (RFC 5545 §3.1), never splitting a UTF-8 character."""
    out, cur, size = [], "", 0
    for ch in line:
        n = len(ch.encode("utf-8"))
        limit = 75 if not out else 74  # continuation lines start with a space
        if size + n > limit:
            out.append(cur)
            cur, size = ch, n
        else:
            cur += ch
            size += n
    out.append(cur)
    return "\r\n ".join(out)


def safe_url(u):
    """Only plain http(s) URLs with a host and no control characters or spaces (no property injection)."""
    u = str(u or "").strip()
    if re.search(r"[\x00-\x20\x7f]", u):
        return None
    p = urlparse(u)
    return u if p.scheme in ("http", "https") and p.netloc else None


def pdate(s):
    try:
        return dt.date.fromisoformat(str(s or "").strip()[:10])
    except ValueError:
        return None


records = []
for path in sorted(glob.glob(os.path.join(A.dir, "programs_*.json"))):
    try:
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
    except Exception as exc:
        print(f"warning: could not read {path}: {exc}", file=sys.stderr)
        continue
    records.extend(data.get("programs", []) if isinstance(data, dict) else data)

stamp = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
lines = ["BEGIN:VCALENDAR", "VERSION:2.0", f"PRODID:{PRODID}", "CALSCALE:GREGORIAN", "METHOD:PUBLISH",
         "X-WR-CALNAME:Master's application deadlines", "X-WR-CALDESC:Built by ms-abroad-agent. Verify each date on the official page."]
seen, count, skipped = set(), 0, 0
for r in records:
    status = str(r.get("status") or "").lower()
    if status != "shortlist" and not A.include_dropped:
        continue
    uni, prog = r.get("university") or "", r.get("program") or ""
    for d in r.get("deadlines") or []:
        day = pdate(d.get("date"))
        if not day:
            continue  # rolling / not published: nothing to put on a calendar
        if day < TODAY and not A.include_passed:
            skipped += 1
            continue
        who = str(d.get("applies_to") or "").lower()
        if "not this applicant" in who or (re.search(r"domestic|citizen|resident|\beea\b|\beu\b", who)
                                           and not re.search(r"international|non-eu|non-eea|all applicants", who)):
            continue  # a home/domestic-only deadline isn't the applicant's deadline
        kind = d.get("type") or "Deadline"
        opening = "open" in kind.lower() and "rolling" not in kind.lower()
        uid_src = f"{uni}|{prog}|{kind}|{day.isoformat()}"
        if uid_src in seen:
            continue
        seen.add(uid_src)
        uid = hashlib.sha1(uid_src.encode("utf-8")).hexdigest()[:20] + "@ms-abroad-agent"
        summary = f"Application window opens: {uni} · {prog}" if opening else f"Deadline ({kind}): {uni} · {prog}"
        desc = "\n".join(x for x in (
            f"{kind} for {prog}, {uni} ({r.get('country') or ''}).",
            f"Applies to: {d.get('applies_to')}" if d.get("applies_to") else "",
            f"Time: {d.get('time_tz')}" if d.get("time_tz") else "Time: not published",
            d.get("note") or "",
            f"Band: {r.get('band')}" if r.get("band") else "",
            f"Official page: {d.get('source_url') or r.get('official_url') or ''}",
            f"Checked on {r.get('checked_on') or 'unknown date'}. Verify on the official page before relying on it; submit at least a day early.",
        ) if x)
        url = safe_url(d.get("source_url")) or safe_url(r.get("official_url")) or ""
        ev = ["BEGIN:VEVENT", f"UID:{uid}", f"DTSTAMP:{stamp}",
              f"DTSTART;VALUE=DATE:{day.strftime('%Y%m%d')}",
              f"DTEND;VALUE=DATE:{(day + dt.timedelta(days=1)).strftime('%Y%m%d')}",
              f"SUMMARY:{esc(summary)}", f"DESCRIPTION:{esc(desc)}", "TRANSP:TRANSPARENT",
              f"CATEGORIES:{esc('Application window' if opening else 'Application deadline')}"]
        if url:
            ev.append(f"URL:{url}")
        for days in ALARMS:
            if day - dt.timedelta(days=days) < TODAY:
                continue  # don't create reminders that would fire in the past
            ev += ["BEGIN:VALARM", "ACTION:DISPLAY", f"DESCRIPTION:{esc(summary)} in {days} day(s)",
                   f"TRIGGER:-P{days}D", "END:VALARM"]
        ev.append("END:VEVENT")
        lines += ev
        count += 1
lines.append("END:VCALENDAR")

with open(A.out, "w", encoding="utf-8", newline="") as fh:
    fh.write("\r\n".join(fold(line) for line in lines) + "\r\n")
print(f"saved {A.out}: {count} events ({skipped} passed deadlines skipped)")
