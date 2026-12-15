# Admit chance: bands, not percentages

Nobody outside an admissions committee knows an applicant's odds. The skill gives a **band** and the **reason**, so the user can judge it for themselves.

| Band | Use when (any strong reason is enough) |
|---|---|
| **Ambitious** | The applicant is below the program's published median/average on a key metric (GPA, GRE Q), **or** the official admit rate is low (roughly under 15%), **or** it is a top-ranked, research-heavy program that publishes no profile and the applicant has no research or publications, **or** a published minimum is only just met. |
| **Target** | The applicant meets every published minimum with some margin and sits around the published median or average, or (with no profile) the program is selective but the profile fits the curriculum well. |
| **Safer** | The applicant is clearly above the published averages and minimums, and the program is large or publishes a high admit rate. "Safer" never means certain. |

## Evidence, in order of preference (record it in `band_basis`)
1. **Official class profile**: published by the university or department (median/average GPA, GRE, admit rate, cohort size, % international). Quote the figures and the year, and link the page.
2. **Official minimums only**: the page gives minimum GPA or test scores but no profile. Say so: a minimum is a floor, not a typical admit.
3. **Anecdotal**: GradCafe, Yocket, Reddit or similar, only to add colour, always labelled `Anecdotal (forum data)`, never the sole basis for `Safer`.
4. **No data**: band from the program's reputation and size plus the applicant's profile; mark it `No published data (low confidence)`.

## Adjusters (mention them in `band_reason` when they apply)
- **Work experience** in the field (2+ years of relevant full-time work) helps professional and coursework master's; it helps less for research master's.
- **Research and publications** matter most for thesis or research-track programs.
- **GRE**: if the program considers it, a quant score well above its published average helps; if it is `Not considered`, ignore it.
- **Funding**: an applicant who *needs* funding at a program that rarely funds master's students should have that stated plainly; it is not part of the band but belongs in the reason.
- **Germany**: admission is often a points-based aptitude assessment (grade, ECTS in specific subject areas, sometimes GRE). If the program publishes its scoring or a grade cutoff, use it. Missing ECTS credits in required subjects is a common reason for rejection, so flag it.
- **Country of degree**: some programs state extra conditions for Indian degrees (e.g. 4-year degree only, or "first class"). Check and apply.

## Never
- Never output a percentage or "X% chance".
- Never present forum-derived numbers as official.
- Never mark `Safer` when a hard minimum is not met: move the program to Not Eligible instead.
