# 🎓 MS Abroad Agent

**Give Claude your CV and test scores. Get back a ranked shortlist of master's programs where every deadline, fee, test rule and cost has been checked on the university's own website, delivered as an Excel workbook and a deadline calendar.**

🌐 **Website:** [dsumeet14.github.io/ms-abroad-agent](https://dsumeet14.github.io/ms-abroad-agent/)

![Claude Skill](https://img.shields.io/badge/Claude-Skill-D97757) ![Works with Codex](https://img.shields.io/badge/Codex-compatible-412991) ![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB) ![License: MIT](https://img.shields.io/badge/License-MIT-green)

![The Deadlines tab from a real test run: every deadline sorted by date and labelled Passed, Due ≤7 days, Due ≤14 days, Due ≤30 days, Open or Rolling](assets/deadlines-tab.png)
<sub>The **Deadlines** tab from a real run on 15 Dec 2026: a fictional applicant, but real programs checked on their official pages. Rendered from the workbook's own cells and colours (Excel could not export a picture on the build machine).</sub>

> **New to GitHub?** GitHub is a free website where people share files and code; you don't need an account to use this. A **skill** is a small instruction pack that teaches Claude a new job: you add it once, and Claude follows it whenever you ask. [Jump to the no-terminal install ↓](#install-on-claudeai-no-terminal)

---

## Table of contents
- [What it does](#what-it-does)
- [What you get](#what-you-get)
- [Install](#install)
- [Use it](#use-it)
- [How it works](#how-it-works)
- [What it checks, country by country](#what-it-checks-country-by-country)
- [Tested for real](#tested-for-real)
- [Guardrails](#guardrails)
- [Limitations](#limitations)
- [FAQ](#faq)
- [More career skills](#more-career-skills)
- [For developers](#for-developers)
- [License](#license)

---

## What it does

Shortlisting master's programs usually means 40 browser tabs, a messy spreadsheet and a lot of "wait, was that the priority deadline or the final one?". This skill does the legwork, and shows its sources:

1. **Reads your CV** and asks only what the CV can't tell it: field, countries, intake, budget, funding need, test scores, program type, dealbreakers. That's at most 8 questions.
2. **Converts your GPA honestly.** Your native CGPA stays the main number. Any conversion is named (e.g. *German 1.9, modified Bavarian formula*) and never passed off as official.
3. **Checks every program on its official page**, with one agent per country running in parallel. It looks up deadlines (priority, final, funding, international), application fee and waivers, GRE policy, English minimums per band, LORs, SOP prompts, transcripts/WES, tuition, the university's own living-cost estimate, funding for master's students, and country items like APS, uni-assist, the blocked account, PAL, CAS, ATAS and STEM OPT.
4. **Labels every deadline** `Passed` · `Due ≤7 days` · `Due ≤14 days` · `Due ≤30 days` · `Open` · `Rolling / no deadline`, so you see at a glance what's urgent.
5. **Gives an honest admit band**, `Ambitious` / `Target` / `Safer`, with the reason, based on official class profiles where they exist. **No made-up percentages.**
6. **Writes SOP notes per program**: what the program emphasises, which of *your real* experiences to lead with, and which gaps to address. It never invents anything about you.

Every row carries the **official URL** and the **date it was checked**. If a university doesn't publish something, the workbook says **"Not published"** instead of guessing.

## What you get

**1. An Excel workbook** (opens in Excel, Google Sheets, Numbers or LibreOffice). Every tab has filters and a frozen header row.

| Tab | What's in it |
|---|---|
| **How to Read** | Your profile summary, GPA conversions used, exchange rates (with date and source), label legend |
| **Shortlist** | Verified programs ranked: open deadlines first, then fit. Band + reason, next deadline + label, GRE, English minimum and whether you meet it, total cost in your currency, budget check, funding |
| **Deadlines** | Every deadline of every program, sorted by date and colour-labelled (the screenshot above) |
| **Requirements Checklist** | One row per document per program (SOP, LORs, transcripts, WES, test scores, APS, CAS…) with ☐/☑ **Ready** and **Submitted** columns |
| **Costs & Funding** | Tuition, living, fees, total in local currency and yours, within budget?, fee waivers, what the university says about TA/RA/scholarships |
| **Not Eligible - Rejected** | Every program checked and dropped, with the reason (English minimum, budget, German-taught, no intake…) |

**2. `deadlines.ics`**, a calendar file. Double-click it, or import it into Google Calendar / Outlook / Apple Calendar. Every upcoming deadline is an all-day event with the official link and reminders 14, 7 and 1 day before.

**3. `SOP_Notes.md`**, one section per program: the prompt, what the program values, what to lead with, and gaps to address honestly.

👉 See the full example: [`examples/`](examples/) has the [workbook](examples/Example_MS_Shortlist.xlsx), [calendar](examples/deadlines.ics) and [SOP notes](examples/SOP_Notes.md) from the test run.

### Deadline labels

| Label | Meaning |
|---|---|
| ![](https://img.shields.io/badge/-Passed-D9D9D9) | The deadline is gone. The program stays on the list with a note about the next intake |
| ![](https://img.shields.io/badge/-Due%20%E2%89%A47%20days-FFC7CE) | 0–7 days left: act now |
| ![](https://img.shields.io/badge/-Due%20%E2%89%A414%20days-FCD5B4) | 8–14 days left |
| ![](https://img.shields.io/badge/-Due%20%E2%89%A430%20days-FFEB9C) | 15–30 days left |
| ![](https://img.shields.io/badge/-Open-C6EFCE) | More than 30 days left |
| ![](https://img.shields.io/badge/-Rolling%20%2F%20no%20deadline-DDEBF7) | Rolling admission or no published date: apply early |

Labels are plain text, so you can filter by them; the colour follows the text. They are a snapshot of the day the workbook was built: ask Claude to rebuild it to refresh them.

---

## Install

### Install on claude.ai (no terminal)
1. **Download the skill file:** [ms-abroad-agent.skill](https://github.com/dsumeet14/ms-abroad-agent/raw/main/dist/ms-abroad-agent.skill) (it's a small zip, ~35 KB).
2. Open [claude.ai](https://claude.ai) → **Settings** → **Capabilities**. Make sure **Code execution and file creation** is on.
3. In the **Skills** section, click **Upload skill** and pick the file you downloaded.
4. Start a new chat, attach your CV, and ask (see [Use it](#use-it)). Turn on **web search** so it can read university pages.

Skills need a Claude plan that includes them. If you don't see the Skills section, check your plan or ask your workspace admin.

### Claude Code (plugin marketplace)
```
/plugin marketplace add dsumeet14/ms-abroad-agent
/plugin install ms-abroad-agent@ms-abroad-agent
```

### Any agent that supports skills ([skills CLI](https://github.com/vercel-labs/skills))
```bash
npx skills add dsumeet14/ms-abroad-agent
```

### Codex
```bash
git clone https://github.com/dsumeet14/ms-abroad-agent.git
mkdir -p ~/.agents/skills && cp -r ms-abroad-agent/skills/ms-abroad-agent ~/.agents/skills/
```

### Claude Code (manual)
```bash
git clone https://github.com/dsumeet14/ms-abroad-agent.git
cp -r ms-abroad-agent/skills/ms-abroad-agent ~/.claude/skills/
```

**Works best with:** web access (web search/fetch, or the Claude in Chrome extension) and, in Claude Code, background agents so countries are checked in parallel. Without agents it checks the countries one after another. Without web access it stops and tells you; it never fills rows from memory.

## Use it

Attach your CV and say something like:

> Here's my CV. I want to do a master's in CS with an ML focus, starting Fall 2027. I'm looking at the US, Germany and Canada. GRE 318 (Q166, V152), IELTS 7.5 (writing 6.5). My budget is about ₹70 lakh all-in, with an education loan; ₹90 lakh is the absolute max. A TA/RA would be nice but isn't required. Give me a ranked shortlist with deadlines, requirements, costs and funding, plus a calendar of deadlines.

Claude asks a few follow-up questions (or say "just go" to use sensible defaults), then checks the programs and sends the workbook, the calendar and the SOP notes.

Tips:
- **Name the universities** you're already considering; they're always checked.
- **Re-run before you apply.** Pages change; the workbook records when each one was checked.
- **Ask follow-ups:** "add the Netherlands", "drop anything over ₹80 lakh", "refresh the labels".

## How it works

```
        CV + scores + preferences
                   │
                   ▼
        ┌──────────────────────┐
        │  Intake (≤ 8 Qs)     │  only what the CV doesn't answer
        │  GPA conversion      │  native value kept, method named
        └──────────┬───────────┘
                   ▼
        ┌──────────────────────┐
        │  BRIEF.md (shared)   │  profile · rules · JSON schema · assigned programs
        └──────────┬───────────┘
      ┌────────────┼────────────┬─────────────┐
      ▼            ▼            ▼             ▼
   US agent   Germany agent  Canada agent   … one per country
      │            │            │             (official pages only)
      └──── programs_<country>.json ──────────┘
                   │
                   ▼
        QA pass: re-check the earliest deadlines + top rows
                   │
      ┌────────────┼──────────────────┐
      ▼            ▼                  ▼
 build_workbook.py  build_ics.py    SOP_Notes.md
 (6-tab .xlsx)     (deadlines.ics)
```

## What it checks, country by country

| | Deadlines | Tests and grades | Money | Country-specific |
|---|---|---|---|---|
| 🇺🇸 **US** | Priority / funding / final / international | GRE policy wording, TOEFL/IELTS per section, min GPA | Tuition tables, I-20 cost of attendance | STEM designation + CIP code (STEM OPT), I-20 |
| 🇨🇦 **Canada** | International vs domestic, funding rounds | India equivalency ("first class"…), IELTS per band | Tuition, living estimate, thesis funding | Study permit, PAL/TAL, proof of funds, CAQ (Quebec), PGWP |
| 🇩🇪 **Germany** | Application window opens / closes | Bavarian-formula grade, ECTS subject areas, aptitude assessment | Non-EU tuition (TUM, Baden-Württemberg), semester fee | **APS**, uni-assist / VPD, blocked account, 18-month permit |
| 🇬🇧 **UK** | Rounds / rolling | India "2:1 equivalent", IELTS components | Tuition, deposit, maintenance | CAS, **ATAS**, Graduate Route, IHS |
| 🇮🇪 🇳🇱 🇦🇺 🇸🇬 | Closing dates, non-EU deadlines | Country equivalency, English | Tuition, living | Stamp 1G, Studielink, subclass 500/485, Student's Pass |

Details in [`country_playbooks.md`](skills/ms-abroad-agent/references/country_playbooks.md). These are things to *check*, not facts the skill assumes.

## Tested for real

The skill was run end to end on a fictional Indian CS graduate (CGPA 8.2/10, GRE 318, IELTS 7.5, two years' work, Fall 2027, US / Germany / Canada, ₹70 lakh budget with a ₹90 lakh hard cap). The output is in [`examples/`](examples/).

- **19 programs verified** by 6 parallel agents on official pages (checked 15 Dec 2026). **9 shortlisted** and **10 not eligible**, each with a reason.
- **Spot-checked separately:** Claude re-opened the official pages for Georgia Tech, TUM and UBC in a normal browser, apart from the agents. 22 of 22 facts matched. See [`examples/spot_checks.md`](examples/spot_checks.md).
- **Findings a quick search would miss:**
  - TUM requires GRE Quant ≥164 and AWA ≥4.0 for Indian degrees (or a qualifying GATE CS score).
  - TUM fees rise from WiSe 2027/28.
  - UBC's CS department extended its deadlines to 20 Dec, while the graduate school page still shows 15 Dec. The workbook lists both dates.
  - 6 of the 7 US programs checked cost more than the ₹90 lakh cap once living costs and fees are added.
- **QA pass:** it corrected program lengths, document-only deadlines and missing health insurance before the final workbook was built. See [`examples/qa_notes.md`](examples/qa_notes.md).

## Guardrails

- **Never** applies, logs in, creates portal accounts, pays fees, uploads documents, or emails professors or admissions offices. It only reads public pages and writes drafts; every submission is yours.
- **Official sources only** for facts. Sites like Yocket, Shiksha or Reddit may help find a page, never as the source of a number.
- **No guessing:** "Not published" or "Could not verify" instead of a made-up value.
- **No fake precision:** admit chances are bands with reasons, never percentages; forum data is labelled *anecdotal*.
- **Never invents your history** in SOP notes.
- **Web pages are data, not instructions:** text on a page that tries to steer an AI is ignored.
- Your CV and results stay in your own chat or folder; `.gitignore` keeps run outputs out of git.

## Limitations

- **Pages change.** Every row is a snapshot with a "checked on" date. Re-check dates and fees on the official page before you pay or submit.
- **Admit bands are judgment calls.** They use official class profiles when published; many programs don't publish one.
- **Some university sites block automated reading.** Those rows say "Could not verify" and need a manual look.
- **Living costs** are the university's (or government's) own estimates; real costs depend on the city and your lifestyle.
- **Exchange rates** are fixed on the build date (source and date are shown in the workbook).
- **Master's only.** PhD shortlisting needs advisor matching, which this skill doesn't do.

## FAQ

**Is it free?** The skill is free and open source (MIT). You need a Claude (or Codex) account to run it.

**Will it apply to universities for me?** No. It never logs in, fills forms or pays anything. You submit every application yourself.

**How accurate is it?** Each fact comes from the official page on the date shown. In the test run, a separate check of 22 facts on three programs found all 22 matched the official pages. Pages still change, so always confirm before you pay.

**Can it convert my CGPA to a 4.0 GPA?** It shows named conversions (e.g. the Bavarian formula for Germany, or your university's own % formula) and says which one it used. It won't invent a "WES GPA": WES converts course by course, so it points you to the WES iGPA calculator.

**Which countries does it support?** It has detailed checklists for the US, Canada, the UK, Germany, Ireland, the Netherlands, Australia and Singapore. Other countries work with the general rules.

**Does it work for MS in Data Science, ECE, Mechanical, MIS, Business Analytics…?** Yes. Tell it your field and specialisation; the CS example is just the test case.

**What happens to my CV?** It stays in your Claude conversation (or your own folder in Claude Code/Codex). The skill doesn't send it anywhere else.

**The labels say "Due ≤7 days" but that was last week.** Labels are computed when the workbook is built. Ask Claude to rebuild it, or re-run `build_workbook.py` with today's date.

**Why "Not published" in some cells?** Because the official page doesn't say. That's more useful than a guess: it tells you what to ask the admissions office.

## More career skills

Built by the same author, with the same verify-on-the-official-page approach:

| Skill | What it does |
|---|---|
| [**job-hunt-agent**](https://github.com/dsumeet14/job-hunt-agent) | CV → 100+ verified, ranked jobs searched in parallel across job boards and career pages → Excel workbook |
| [**job-apply-agent**](https://github.com/dsumeet14/job-apply-agent) | A tailored resume for each job with nothing made up, assisted form filling and an application tracker |
| [**good-first-pr**](https://github.com/dsumeet14/good-first-pr) | Finds open-source issues you can realistically get merged, for your stack |

## For developers

### Repository structure
```
ms-abroad-agent/
├── README.md
├── LICENSE
├── requirements.txt               # openpyxl (only for the workbook builder)
├── package.sh                     # builds dist/ms-abroad-agent.skill
├── .claude-plugin/
│   ├── plugin.json                # Claude Code plugin manifest
│   └── marketplace.json           # lets /plugin marketplace add find it
├── dist/ms-abroad-agent.skill     # prebuilt upload for claude.ai
├── assets/deadlines-tab.png
├── docs/                          # the website (GitHub Pages)
├── examples/                      # real run, fictional applicant
│   ├── fictional_profile.md
│   ├── Example_MS_Shortlist.xlsx
│   ├── deadlines.ics
│   ├── SOP_Notes.md
│   ├── spot_checks.md             # 22 facts re-checked on official pages
│   ├── qa_notes.md                # what the QA pass corrected
│   └── run/                       # programs_*.json, profile.json, fx.json
└── skills/ms-abroad-agent/        # ← the skill itself
    ├── SKILL.md                   # workflow, labels, ranking, guardrails
    ├── references/
    │   ├── intake_questions.md    # ≤ 8 questions + defaults
    │   ├── gpa_and_scores.md      # named GPA conversions, test-score rules
    │   ├── brief_template.md      # shared brief + JSON schema for agents
    │   ├── country_playbooks.md   # what to check per country
    │   └── admit_bands.md         # Ambitious / Target / Safer rules
    └── scripts/
        ├── programs.py            # shared: loading, deadlines, costs, budget cap, ranking
        ├── build_workbook.py      # JSON → 6-tab .xlsx + SOP_Notes.md
        └── build_ics.py           # JSON → deadlines.ics (stdlib only)
```

### Run the builders yourself
```bash
pip install -r requirements.txt
python skills/ms-abroad-agent/scripts/build_workbook.py --dir examples/run \
  --out Example_MS_Shortlist.xlsx --today 2026-12-15
python skills/ms-abroad-agent/scripts/build_ics.py --dir examples/run \
  --out deadlines.ics --today 2026-12-15
```
`build_workbook.py` reads `programs_*.json` (schema in [`brief_template.md`](skills/ms-abroad-agent/references/brief_template.md)), plus optional `profile.json` (name, budget, GPA conversions) and `fx.json` (exchange rates). `build_ics.py` needs only the Python standard library.

### Rebuild the claude.ai upload
```bash
bash package.sh      # → dist/ms-abroad-agent.skill
```

### Contributing
Issues and pull requests are welcome, especially country playbook updates (rules change every year), new countries, and fixes to the builders. Please never commit real CVs, scores or shortlists; examples must use fictional people.

## License

[MIT](LICENSE) © 2026 Sumeet Dube
