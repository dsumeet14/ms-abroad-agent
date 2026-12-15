# What the QA pass changed

The six agents' results went through a QA pass before the final workbook was built (test run of **15 December 2026**, fictional applicant). These are the corrections, so you can see where an automated first pass goes wrong. The JSON files in [`run/`](run/) already include them.

| What was wrong | Fix | Effect |
|---|---|---|
| Georgia Tech and Buffalo were costed for 18 months, shorter than the length used by the university | Costed at 24 months with four semesters of tuition; "use the university's stated length" is now a rule in the agent brief | Georgia Tech came to ₹106.9 lakh and Buffalo to ₹94.0 lakh. Both moved to *Not Eligible* (cap: ₹90 lakh) |
| NC State's total left out mandatory health insurance, and per-year costs were applied to calendar months instead of academic years | Insurance added to fees; records now carry `cost_years` (1.5 for three semesters) | The total went up to about ₹97.5 lakh, above the cap |
| Each agent applied the budget cap with its own exchange rate | The builder applies one cap with one set of dated rates | Same rule for every country |
| UBC's transcript and reference dates were recorded as "Final" deadlines | Retyped as `Transcripts due` and `References due`; the builder treats document deadlines separately | UBC's final deadline is 20 Dec 2026 (extended), not 15 Jan 2027 |
| Some deadlines had no date ("not published") and could have shown as *Rolling* | Removed from the data; the builder skips undated deadlines unless they are marked rolling | No false *Rolling* labels |
| Concordia and Dalhousie list later dates for domestic applicants | The builder leaves out domestic-only deadlines | Only dates for international applicants are shown |
| Concordia: sources disagreed on 1 Feb or 1 Mar | Program page re-opened: it says 1 March for international applicants | 1 Mar 2027 kept, with a note that 1 Feb is the safer target |
| Some agents scored fit from 0 to 10 instead of 0 to 100 | The builder detects this per file and rescales | Rankings are comparable across countries |
| The calendar still listed Georgia Tech and Buffalo after the cap had removed them | Both builders now share `scripts/programs.py` | The calendar has 13 events, all for shortlisted programs |

The separate fact check of three programs is in [`spot_checks.md`](spot_checks.md).
