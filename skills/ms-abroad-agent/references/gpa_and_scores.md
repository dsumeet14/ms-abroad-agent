# GPA and test scores: report honestly, convert carefully

Getting this wrong quietly ruins a shortlist: a program looks "safe" because the GPA was converted generously, or "out of reach" because it was converted harshly. Rules:

1. **Always keep the native value and its scale** (e.g. `8.2/10 CGPA`, `74%`, `3.4/4.0`). It is the primary number.
2. **Convert only when a program or country needs it, and only with a named method.** Write the method next to every converted number.
3. **Never present a conversion as official** unless the university or evaluator published that exact method. Most US programs say: report your GPA on your institution's scale and do not convert it.
4. When a program publishes its own equivalence for the applicant's country (very common in the UK, Canada, Australia and the Netherlands), **use that table**, quote it, and link it.

## Conversion methods (name them exactly like this in the workbook)

| Method name | Formula / source | When to use | Caveats |
|---|---|---|---|
| **Native** | As printed on the transcript | Always shown | — |
| **University formula** | The CGPA→% formula printed on the applicant's transcript or published by their university. Common forms: `CGPA × 10`, `(CGPA − 0.75) × 10`, `CGPA × 9.5` | When a program asks for a percentage (UK, Canada, Australia often state Indian requirements in %) | Use the applicant's own university's formula. If there is none, don't invent a percentage: give the CGPA and say "no official % conversion". |
| **Modified Bavarian formula** | German grade = `1 + 3 × (Nmax − Nd) / (Nmax − Nmin)`; Nmax = best grade (10), Nmin = minimum *passing* grade at the applicant's university (often 4.0, 5.0 or 6.0 on 10-point scales), Nd = applicant's grade | Germany (1.0 best, 4.0 pass). uni-assist and most German universities use it. | Result depends heavily on Nmin, so state the Nmin you used and ask the applicant if unsure. Example: 8.2/10 → 1.9 with Nmin 4.0, 2.08 with Nmin 5.0. Some universities compute it themselves (e.g. via uni-assist's VPD): say so. |
| **WES iGPA** | World Education Services converts **course by course** with its own grade tables; the free WES iGPA calculator on wes.org gives an estimate | US/Canadian programs that require or accept a WES (ICAP/course-by-course) evaluation | Cannot be computed exactly from a CGPA alone. Don't state a WES GPA unless the applicant ran the calculator or has the evaluation. |
| **Simple proportional** | `CGPA / 10 × 4` | Only as a rough orientation when nothing else exists | Not used by admissions offices. Label it "rough only". Never use it to rule a program in or out. |

### Worked example (fictional applicant)
Indian B.E., CGPA **8.2/10**, minimum passing grade 4.0, no university % formula on the transcript:
- Native: 8.2/10. Use this for US applications.
- Germany: 1 + 3 × (10 − 8.2) / (10 − 4.0) = **1.9** (modified Bavarian, Nmin 4.0).
- Percentage: not stated, because the transcript publishes no formula. A UK or Canadian program that states its requirement as a 10-point CGPA (e.g. "7.5/10") can be compared directly.
- 4-point: 3.28 simple proportional (**rough only**); for a real WES iGPA, use the WES calculator with your marksheets.

## Test scores

| Test | Scale | What to record | Notes |
|---|---|---|---|
| GRE General | V 130–170, Q 130–170, AWA 0–6 | Total + each section + test date | Valid 5 years. Record each program's policy exactly: `Required`, `Optional`, `Recommended`, `Not considered`, or `Not published`; "not required but considered" counts as `Optional`. Note any published minimum or average. |
| GMAT (Focus Edition) | 205–805 | Total + sections | Mostly business analytics / MIS programs. |
| IELTS Academic | 0–9 (overall + 4 bands) | Overall + lowest band | Many programs set a minimum per band (e.g. 6.5 overall, no band below 6.0). Check both. UKVI IELTS may be needed for some UK cases. |
| TOEFL iBT | 0–120 (and, from January 2026, a 1–6 band score) | Total + sections + which scale | Check which scale the program quotes. Note whether MyBest scores and the Home Edition are accepted. |
| Duolingo English Test | 10–160 | Total | Many programs don't accept it; Germany and the UK accept it least often. |
| PTE Academic | 10–90 | Overall + sections | Common in Australia, growing in the UK and Canada. |

**English waivers:** some programs waive the test for applicants whose degree was taught in English (Indian degrees sometimes qualify, often with a medium-of-instruction letter). Record a waiver only if the official page says so for that country.

**`english_meets` column:** `Yes` only if the applicant's score meets **every** published minimum (overall and sections). `No` if any fails. `Check` if the program's minimum isn't published or the applicant hasn't taken the test.
