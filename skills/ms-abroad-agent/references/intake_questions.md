# Intake questions: ask these BEFORE any searching

The shortlist is only as good as the brief. **Never ask what the CV already answers** (degree, university, graduation year, CGPA, projects, work experience, publications). Read those from the CV. Ask only what a CV can't tell you: goals, constraints, money and dealbreakers.

1. **Read the CV first** and pre-fill everything it answers. Also use anything the user already said in the conversation.
2. **Ask only what is still unknown**, in short rounds. Use the multiple-choice question tool when available (max ~4 questions per round, most important first, sensible options + "Other"). Otherwise ask in plain text as a short numbered list.
3. **Confirm the pre-filled facts in one line** so a CV misread doesn't spread to every agent.
4. If the user says "just go" or doesn't answer, use the defaults below, list them at the top of the first update, and proceed.

**Don't overload.** Hard limit: **2 rounds, ≤ 8 questions total.** Round 1 is always asked (minus what's known). From Round 2 pick only the questions whose answer would change the shortlist for *this* applicant. Round 3 is confirm-only.

---

## Round 1: must-haves (always ask if not known)

| # | Question | Why it matters | Default if unanswered |
|---|---|---|---|
| 1 | **Field and specialisation**: e.g. CS (ML/AI, systems, security), Data Science, ECE (VLSI, embedded), Mechanical, MBA-adjacent (MSBA, MIS)? | Picks departments and curricula | The field of the bachelor's degree, specialisation from CV projects |
| 2 | **Target countries** (US, Canada, UK, Germany, Ireland, Netherlands, Australia, Singapore, other) | One verification agent per country | US + Germany + Canada |
| 3 | **Intake**: Fall 2027 / Spring 2028 / Fall 2028? (Germany: winter or summer semester) | Which deadlines apply; Spring has fewer programs | Next Fall |
| 4 | **Budget**: total you can spend for the *whole* program, tuition + living (currency), and whether an education loan is planned | The most common hard filter | Ask; if unknown, show costs, don't filter |
| 5 | **Funding need**: need a TA/RA/scholarship to go at all, would like one, or self-funded? | Changes which programs and deadlines matter (funding deadlines are often earlier) | Would like one, not required |

## Round 2: scores and fit (pick the relevant ones)

| # | Question | Why it matters | Default |
|---|---|---|---|
| 6 | **GPA and its scale** if the CV doesn't show it clearly (e.g. "8.2/10 CGPA", "72%", "3.4/4"); and your university's **minimum passing grade** and any official CGPA→% formula printed on your transcript | Needed for honest conversion: see `gpa_and_scores.md` | Use the CV value; Nmin 4.0 for 10-point; say so |
| 7 | **Test scores**: GRE (V/Q/AWA) or GMAT; English test (TOEFL / IELTS / Duolingo / PTE) with section scores, or planned test dates | GRE policies and English minimums are hard filters | "Not taken yet": filter by policy, flag requirements |
| 8 | **Program type**: thesis or coursework, 1 year or 2 years, co-op/internship, STEM-designated only (US)? | Ranking and filters | Either; STEM-designated preferred for US |
| 9 | **Dealbreakers**: e.g. no GRE-required programs, no German-language requirement, no cities with very high rent, must allow spouse work, nothing above X total cost | Hard filters | None beyond budget |
| 10 | **Research and publications** not on the CV, and **work experience** details (months, full-time or not) if unclear | Admit band and SOP notes | Use the CV as written |
| 11 | **Universities you already have in mind** (dream schools, ones to exclude) | Always checked by name | None |

## Round 3: output (confirm-only: state these defaults, don't ask)

| # | Item | Default |
|---|---|---|
| 12 | Output | Excel workbook + `deadlines.ics` + `SOP_Notes.md` |
| 13 | Home currency for cost totals | From the applicant's location (e.g. INR for India) with the FX rate and date stated |
| 14 | How many programs | 4–8 per country after verification; quality over quantity |
| 15 | Parallel agents (one per country)? They only read public pages; they never apply, log in or contact anyone. | Yes |

---

## Standard requirements, applied even if the user doesn't mention them
- Every row is **verified on the official university page**, with the URL and the date checked. `Not published` when the page is silent.
- Deadlines: priority, final, funding/scholarship and international-applicant deadlines are listed **separately**, with time zone if given.
- Costs show tuition, the university's own living-cost estimate (or an official government figure, labelled), application fee and fee waiver.
- Requirements include LORs, SOP/essay prompts, transcripts and credential evaluation (WES etc.), portfolio, and country-specific items (APS, uni-assist, blocked account, PAL, CAS, ATAS, STEM OPT).
- Admit chance is a **band with a reason**, never a percentage.
- A **Not Eligible / Rejected** tab explains every program that was checked and dropped.
