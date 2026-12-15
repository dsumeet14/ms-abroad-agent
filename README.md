# MS Abroad Agent: MS university shortlist skill for Claude

Give Claude your CV and test scores. Get a ranked shortlist of master's programs in Excel, with every deadline, fee, test rule and cost checked on the university's own website, plus a deadline calendar.

[Website](https://dsumeet14.github.io/ms-abroad-agent/) · [Example shortlist](examples/) · [Install](#install) · [FAQ](#faq) · [Report an issue](https://github.com/dsumeet14/ms-abroad-agent/issues)

[![Python 3.9+](https://img.shields.io/badge/Python-3.9%2B-42526A?style=flat-square&labelColor=0F2138)](requirements.txt) [![License: MIT](https://img.shields.io/badge/License-MIT-42526A?style=flat-square&labelColor=0F2138)](LICENSE)

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/hero-dark.png">
  <img src="docs/hero.png" width="1200" alt="Timeline of application deadlines for seven master's programs, November 2026 to May 2027. A marker shows the day the dates were checked, 15 December 2026. Each row names the official website the dates were read on.">
</picture>

<sub>Seven of the nine shortlisted programs from a real run on 15 Dec 2026. The applicant is fictional; the programs and dates are real. Dates change, so always confirm on the official page before you apply.</sub>

## Quick start

A skill is a small instruction pack that teaches Claude a new job. You add it once, and Claude follows it whenever you ask.

**On claude.ai, without a terminal:** [download the skill file](https://github.com/dsumeet14/ms-abroad-agent/raw/main/dist/ms-abroad-agent.skill) (about 35 KB), then [upload it in four steps](#install-on-claudeai-no-terminal). You don't need a GitHub account.

**In Claude Code, Codex or another agent that supports skills:**

```bash
npx skills add dsumeet14/ms-abroad-agent
```

Then attach your CV and ask. Change the details to yours:

```text
Here's my CV. I want to do a master's in CS with an ML focus, starting Fall 2027.
I'm looking at the US, Germany and Canada. GRE 318 (Q166, V152), IELTS 7.5
(writing 6.5). My budget is about ₹70 lakh all-in, with an education loan;
₹90 lakh is the absolute max. A TA/RA would be nice but isn't required.
Give me a ranked shortlist with deadlines, requirements, costs and funding,
plus a calendar of deadlines.
```

Claude asks a few follow-up questions, or say "just go" to use sensible defaults. It then checks the programs and sends three files.

## Install

### Install on claude.ai (no terminal)

1. Download [ms-abroad-agent.skill](https://github.com/dsumeet14/ms-abroad-agent/raw/main/dist/ms-abroad-agent.skill). It's a small zip file.
2. Open [claude.ai](https://claude.ai), go to **Settings**, then **Capabilities**, and make sure **Code execution and file creation** is on.
3. In the **Skills** section, click **Upload skill** and pick the file.
4. Start a new chat, turn on **web search** so it can read university pages, attach your CV and ask.

Skills need a Claude plan that includes them. If you don't see the Skills section, check your plan or ask your workspace admin.

### Install in Claude Code

```text
/plugin marketplace add dsumeet14/ms-abroad-agent
/plugin install ms-abroad-agent@ms-abroad-agent
```

<details>
<summary>Other installs: skills CLI, Codex, manual copy</summary>

**Any agent that supports skills**, with the [skills CLI](https://github.com/vercel-labs/skills):

```bash
npx skills add dsumeet14/ms-abroad-agent
```

**Codex:**

```bash
git clone https://github.com/dsumeet14/ms-abroad-agent.git
mkdir -p ~/.agents/skills && cp -r ms-abroad-agent/skills/ms-abroad-agent ~/.agents/skills/
```

**Claude Code, manual copy:**

```bash
git clone https://github.com/dsumeet14/ms-abroad-agent.git
cp -r ms-abroad-agent/skills/ms-abroad-agent ~/.claude/skills/
```

</details>

It needs web access: web search and fetch, or the Claude in Chrome extension. Without it, the skill stops and tells you; it never fills rows from memory. In Claude Code, background agents check the countries in parallel. Elsewhere, it checks them one after another.

## What you get

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/shortlist-dark.png">
  <img src="docs/shortlist.png" width="1200" alt="Shortlist tab of the example workbook: nine ranked programs with country, admit band, next deadline, GRE rule, estimated total cost in lakh rupees and a budget check.">
</picture>

<sub>Key columns of the Shortlist tab from the same run. Open the [workbook](examples/Example_MS_Shortlist.xlsx), the [calendar](examples/deadlines.ics) or the [SOP notes](examples/SOP_Notes.md).</sub>

**An Excel workbook** with six tabs, each with filters and a frozen header row. It opens in Excel, Google Sheets, Numbers and LibreOffice.

| Tab | What's in it |
|---|---|
| Shortlist | Verified programs, open deadlines first, then fit. Band and reason, next deadline, GRE, English minimum and whether you meet it, total cost in your currency, budget check, funding |
| Deadlines | Every deadline of every program, sorted by date and labelled |
| Requirements Checklist | One row per document per program (SOP, LORs, transcripts, WES, test scores, APS, CAS) with Ready and Submitted columns to tick |
| Costs & Funding | Tuition, living costs and fees, the total in local currency and yours, budget check, fee waivers, and what the university says about TA, RA and scholarships |
| Not Eligible - Rejected | Every program checked and dropped, with the reason: English minimum, budget, German-taught, no intake and so on |
| How to Read | Your profile summary, the GPA conversions used, exchange rates with date and source, and the label legend |

**A calendar file**, `deadlines.ics`. Double-click it, or import it into Google Calendar, Outlook or Apple Calendar. Every upcoming deadline is an all-day event with the official link and reminders 14, 7 and 1 day before.

**SOP notes**, `SOP_Notes.md`, with one section per program: the prompt, what the program values, which of your real experiences to lead with, and which gaps to address honestly.

Every row has the official URL and the date it was checked. If a university doesn't publish something, the workbook says "Not published".

<details>
<summary>What the deadline labels mean</summary>

| Label | Colour in Excel | Meaning |
|---|---|---|
| Passed | Grey | The deadline is gone. The program stays on the list with a note about the next intake |
| Due ≤7 days | Red | 0 to 7 days left: act now |
| Due ≤14 days | Orange | 8 to 14 days left |
| Due ≤30 days | Yellow | 15 to 30 days left |
| Open | Green | More than 30 days left |
| Rolling / no deadline | Blue | Rolling admission or no published date: apply early |

Labels are plain text, so you can filter by them; the colour follows the text. They are a snapshot of the day the workbook was built. Ask Claude to rebuild it to refresh them.

<img src="assets/deadlines-tab.png" width="900" alt="The Deadlines tab with its Excel colours: passed dates in grey, dates due within seven days in red, open dates in green">

<sub>The Deadlines tab, rendered from the workbook's own cells and colours.</sub>

</details>

## How it works

1. **It reads your CV** and asks only what the CV can't tell it, in at most 8 questions: field, countries, intake, budget, funding need, test scores, program type and dealbreakers.
2. **It keeps your GPA as it is.** Your native CGPA stays the main number. Any conversion is named, such as "German 1.9, modified Bavarian formula", and never passed off as official.
3. **It writes one shared brief** with your profile, the rules, the data format and the programs to check.
4. **One agent per country reads the official pages.** Each looks up deadlines (priority, final, funding, international), application fee and waivers, GRE policy, English minimums per band, LORs, SOP prompts, transcripts and WES, tuition, the university's own living-cost estimate, funding for master's students, and country rules such as APS, uni-assist, the blocked account, PAL, CAS, ATAS and STEM OPT.
5. **A QA pass re-checks** the earliest deadlines and the top rows.
6. **It ranks the programs** and gives each an admit band, Ambitious, Target or Safer, with the reason. Bands use official class profiles where they exist.
7. **Two scripts build the files** from the checked data: the workbook with the SOP notes, and the calendar.

Three tips:

- **Name the universities** you're already considering. They're always checked.
- **Run it again before you apply.** Pages change, and the workbook records when each one was checked.
- **Ask follow-ups**, such as "add the Netherlands", "drop anything over ₹80 lakh" or "refresh the labels".

## What it checks, country by country

| Country | Deadlines | Tests and grades | Money | Visa and paperwork |
|---|---|---|---|---|
| **United States** | Priority, funding, final, international | GRE policy wording, TOEFL or IELTS per section, minimum GPA | Tuition tables, I-20 cost of attendance | STEM designation and CIP code (STEM OPT), I-20 |
| **Canada** | International and domestic, funding rounds | India equivalency ("first class"), IELTS per band | Tuition, living estimate, thesis funding | Study permit, PAL/TAL, proof of funds, CAQ (Quebec), PGWP |
| **Germany** | Application window opens and closes | Bavarian-formula grade, ECTS subject areas, aptitude assessment | Non-EU tuition (TUM, Baden-Württemberg), semester fee | APS, uni-assist and VPD, blocked account, 18-month permit |
| **United Kingdom** | Rounds or rolling | India "2:1 equivalent", IELTS components | Tuition, deposit, maintenance | CAS, ATAS, Graduate Route, IHS |
| **Ireland, Netherlands, Australia, Singapore** | Closing dates, non-EU deadlines | Country equivalency, English | Tuition, living costs | Stamp 1G, Studielink, subclass 500 and 485, Student's Pass |

These are things to check, not facts the skill assumes. The full lists are in [`country_playbooks.md`](skills/ms-abroad-agent/references/country_playbooks.md).

## What a real run found

We ran it end to end for a fictional computer science graduate from India: CGPA 8.2/10, GRE 318, IELTS 7.5, two years of work, Fall 2027, the US, Germany and Canada, a ₹70 lakh budget with a ₹90 lakh hard cap.

Six parallel agents checked **19 programs** on official pages on 15 Dec 2026. **9 were shortlisted** and **10 ruled out**, each with a reason. Along the way they found:

- **A GRE rule for Indian degrees.** TU Munich (TUM) asks for GRE Quant 164 and writing 4.0 or higher, or a qualifying GATE CS score.
- **Two official dates for one program.** UBC's computer science department extended its deadline to 20 Dec, while the graduate school page still showed 15 Dec. The workbook lists both.
- **The full cost of a US degree.** 6 of the 7 US programs checked went over the ₹90 lakh cap once living costs and fees were added.
- **A fee rise.** TUM's fees go up from winter semester 2027/28.

In a separate check, Claude re-opened the official pages for Georgia Tech, TUM and UBC in a normal browser and compared 22 facts. All 22 matched: see [the spot checks](examples/spot_checks.md). The QA pass also corrected program lengths, document-only deadlines and missing health insurance before the final workbook: see [the QA notes](examples/qa_notes.md).

## What it will never do

- **Apply for you.** It doesn't log in, create portal accounts, pay fees or upload documents. Every submission is yours.
- **Contact anyone.** It doesn't email professors or admissions offices.
- **Guess.** You get "Not published" or "Could not verify" instead of a made-up value. Admit chances are bands with reasons, never percentages.
- **Quote a forum as fact.** Yocket, Shiksha or Reddit may help find a page, but never supply a number. Forum data is labelled "anecdotal".
- **Invent your history** in the SOP notes.
- **Take orders from a web page.** Text that tries to steer an AI is ignored.

## Limits

- **Pages change.** Every row is a snapshot with a "Checked on" date. Re-check dates and fees on the official page before you pay or submit.
- **Admit bands are judgment calls.** Many programs don't publish a class profile.
- **Some university sites block automated reading.** Those rows say "Could not verify" and need a manual look.
- **Living costs are estimates** from the university or the government. Yours depend on the city and how you live.
- **Exchange rates are fixed** on the day the workbook is built. The source and date are in the workbook.
- **Master's only.** PhD shortlisting needs advisor matching, which this skill doesn't do.

## FAQ

**Is it free?**<br>
Yes. It's free and open source (MIT). You need a Claude or Codex account to run it.

**Will it apply to universities for me?**<br>
No. It never logs in, fills forms or pays anything. You submit every application yourself.

**How accurate is it?**<br>
Each fact comes from the official page on the date shown. In the test run, 22 of 22 separately checked facts on three programs matched the official pages. Pages still change, so always confirm before you pay.

**Can it convert my CGPA to a 4.0 GPA?**<br>
It shows named conversions, such as the Bavarian formula for Germany or your university's own percentage formula, and says which one it used. It won't invent a "WES GPA". WES converts course by course, so it points you to the WES iGPA calculator.

**Which countries does it support?**<br>
It has detailed checklists for the US, Canada, the UK, Germany, Ireland, the Netherlands, Australia and Singapore. Other countries work with the general rules.

**Does it work for an MS in Data Science, ECE, Mechanical, MIS or Business Analytics?**<br>
Yes. Tell it your field and specialisation. Computer science is just the test case.

**What happens to my CV?**<br>
It stays in your Claude conversation, or in your own folder in Claude Code or Codex. The skill doesn't send it anywhere else, and `.gitignore` keeps run outputs out of git.

**Why does a label say "Due ≤7 days" when that was last week?**<br>
Labels are computed when the workbook is built. Ask Claude to rebuild it, or run `build_workbook.py` again with today's date.

**Why do some cells say "Not published"?**<br>
Because the official page doesn't say. That's more useful than a guess: it tells you what to ask the admissions office.

## For developers

<details>
<summary>Run the builders yourself</summary>

```bash
pip install -r requirements.txt
python skills/ms-abroad-agent/scripts/build_workbook.py --dir examples/run \
  --out Example_MS_Shortlist.xlsx --today 2026-12-15
python skills/ms-abroad-agent/scripts/build_ics.py --dir examples/run \
  --out deadlines.ics --today 2026-12-15
```

`build_workbook.py` reads `programs_*.json` (schema in [`brief_template.md`](skills/ms-abroad-agent/references/brief_template.md)), plus optional `profile.json` (name, budget, GPA conversions) and `fx.json` (exchange rates). `build_ics.py` needs only the Python standard library.

Rebuild the claude.ai upload, `dist/ms-abroad-agent.skill`:

```bash
bash package.sh
```

Render the images on this page and the social preview (needs Chrome, Chromium or Edge):

```bash
python tools/render_previews.py
```

</details>

<details>
<summary>Repository structure</summary>

```text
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
├── docs/                          # the website (GitHub Pages) and preview images
├── tools/
│   ├── render_previews.py         # renders the images in docs/
│   └── previews/                  # their HTML sources
├── examples/                      # real run, fictional applicant
│   ├── fictional_profile.md
│   ├── Example_MS_Shortlist.xlsx
│   ├── deadlines.ics
│   ├── SOP_Notes.md
│   ├── spot_checks.md             # 22 facts re-checked on official pages
│   ├── qa_notes.md                # what the QA pass corrected
│   └── run/                       # programs_*.json, profile.json, fx.json
└── skills/ms-abroad-agent/        # the skill itself
    ├── SKILL.md                   # workflow, labels, ranking, guardrails
    ├── references/
    │   ├── intake_questions.md    # up to 8 questions, with defaults
    │   ├── gpa_and_scores.md      # named GPA conversions, test-score rules
    │   ├── brief_template.md      # shared brief and JSON schema for agents
    │   ├── country_playbooks.md   # what to check per country
    │   └── admit_bands.md         # Ambitious / Target / Safer rules
    └── scripts/
        ├── programs.py            # shared: loading, deadlines, costs, budget cap, ranking
        ├── build_workbook.py      # JSON to 6-tab .xlsx and SOP_Notes.md
        └── build_ics.py           # JSON to deadlines.ics (standard library only)
```

</details>

## More from this maker

- [Job Hunt Agent](https://github.com/dsumeet14/job-hunt-agent) turns your CV into 100+ verified, ranked jobs in an Excel workbook, searched in parallel across job boards and career pages.
- [Job Apply Agent](https://github.com/dsumeet14/job-apply-agent) writes a tailored resume for each job with nothing made up, helps fill the forms and tracks your applications.
- [Good First PR](https://github.com/dsumeet14/good-first-pr) finds open-source issues you can realistically get merged, for your stack.

## Contributing

Issues and pull requests are welcome, especially country playbook updates (rules change every year), new countries and fixes to the builders. Please never commit real CVs, scores or shortlists; examples must use fictional people.

## License

[MIT](LICENSE) © 2026 Sumeet Dube. Not affiliated with Anthropic, OpenAI or any university.
