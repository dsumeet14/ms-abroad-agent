# Spot-checks of the test run

Claude re-opened three records in a normal browser tab, in a pass separate from the agents that collected them, and compared them field by field with the official pages on **15 December 2026**.

| # | Program | Fields compared | Result |
|---|---|---|---|
| 1 | Georgia Tech: MS Computer Science (US) | Deadline (Feb 1, fall only); GRE policy (not required, considered if sent); IELTS 7.5 with R/L/S 6.5, W 5.5; TOEFL 100 (old scale) / 5.0 (new scale); out-of-country tuition $16,540 per semester (12+ credit hours, Fall 2026); mandatory student fees $758 per semester | **6 / 6 match** |
| 2 | TUM: M.Sc. Informatics (Germany) | Window 1 Feb–31 May (WiSe); 31 Mar recommended for visa applicants; GRE required for Indian degrees, Q ≥ 164 and AWA ≥ 4.0 ("lower scores will not be accepted"), GATE CS as alternative; APS required for Indian degrees; uni-assist VPD required for non-German degrees; non-EU master's fee rising to €4,600 or €6,800 per semester from WiSe 2027/28 | **7 / 7 match** |
| 3 | UBC: MSc Computer Science (Canada) | Application deadline 15 Dec 2026 for September 2027; department extension to 20 Dec 2026 (UBC-wide technical issues); transcripts due 16 Dec 2026; references due 15 Jan 2027; international application fee CAD 168.25; IELTS 7.0 with 6.5 in each band; international tuition CAD 10,283.28 per year; "fully-funded" research MSc; master's students exempt from PAL from 1 Jan 2026 | **9 / 9 match** |

Sources: [GT admission requirements](https://www.cc.gatech.edu/ms-computer-science-admission-requirements), [GT bursar Fall 2026](https://bursar.gatech.edu/fall_2026), [TUM M.Sc. Informatics](https://www.cit.tum.de/en/cit/studies/degree-programs/master-informatics/), [TUM tuition fees](https://www.tum.de/en/studies/fees/tuition), [UBC G+PS program page](https://www.grad.ubc.ca/prospective-students/graduate-degree-programs/master-of-science-computer-science), [UBC CS admissions](https://www.cs.ubc.ca/students/grad/admissions).

Notes:
- Georgia Tech ended up on the *Not Eligible* tab because its estimated total cost (tuition + fees + the university's I-20 living estimate) is above the fictional applicant's ₹90 lakh cap. The facts behind that decision are the ones checked above.
- TUM ended up on the *Not Eligible* tab because the applicant's GRE AWA (3.5) is below TUM's published 4.0 minimum for Indian degrees. That is exactly the kind of rule a shortlist built from memory or a blog post would miss.
- Where TUM's page gives two possible fee tiers without saying which applies to Informatics, the agent used the higher one and said so in the tuition basis.
- UBC's extension covers "application and document submission deadlines", but the graduate school page still shows 15 Dec (application) and 16 Dec (transcripts). Treat the earlier dates as the safe ones.
- UBC's deadline fell **on the test day**, so it shows as `Due ≤7 days`, with the extension to 20 Dec on its own row. The agent recorded the transcript and referee dates as extra "Final" deadlines. The facts were right but the type was wrong, and it inflated the program's "final deadline". QA retyped them as `Transcripts due` / `References due`, and the builder now treats supporting-document deadlines separately.

**Total: 22 of 22 checked facts matched the official pages.**
