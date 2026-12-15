# Example applicant: fictional

**Aditi Rao is not a real person.** This profile was made up to test the skill end to end. The program data in this folder is real: it was read from official university and government pages on **15 December 2026**, and it will go out of date. Don't apply from this example; run the skill on your own profile.

| | |
|---|---|
| Degree | B.E. Computer Engineering, 4 years, Indian state university, graduated 2024 |
| GPA | 8.2/10 CGPA. Minimum passing grade 4.0; no official CGPA→% formula on the transcript |
| GPA conversions shown | German 1.9 (modified Bavarian, Nmin 4.0) · 3.28/4 simple proportional (rough only) · WES iGPA not computed |
| GRE | 318 (Q 166, V 152, AWA 3.5) |
| English | IELTS Academic 7.5 (L 8.0, R 7.5, W 6.5, S 7.0) |
| Work | 2 years full-time backend engineer at a payments fintech (Java/Spring Boot, Python, Kafka, PostgreSQL, AWS) + 6-month internship |
| Research | None |
| Goal | CS master's with an ML/AI focus, Fall 2027 (Germany: winter semester 2027/28) |
| Countries | US, Germany, Canada |
| Budget | ₹70 lakh total for the whole program (tuition + living), education loan planned; hard cap ₹90 lakh |
| Funding | Would like a TA/RA/scholarship, not required |
| Program type | Thesis or coursework, 1–2 years; US programs must be STEM-designated |
| Dealbreakers | German-taught programs; total cost above ₹90 lakh |

The prompt used:

> Here's my CV. I want to do a master's in CS with an ML focus, starting Fall 2027. I'm looking at the US, Germany and Canada. GRE 318 (Q166, V152), IELTS 7.5 (writing 6.5). My budget is about ₹70 lakh all-in, with an education loan; ₹90 lakh is the absolute max. A TA/RA would be nice but isn't required. Give me a ranked shortlist with deadlines, requirements, costs and funding, plus a calendar of deadlines.

Files from that run:
- `Example_MS_Shortlist.xlsx`: the workbook (six tabs)
- `deadlines.ics`: the calendar (upcoming deadlines only, with reminders)
- `SOP_Notes.md`: per-program drafting notes
- `spot_checks.md`: 22 facts compared with the official pages
- `qa_notes.md`: what the QA pass corrected
- `run/`: the raw JSON written by the six agents (two per country), plus `profile.json` and `fx.json`
