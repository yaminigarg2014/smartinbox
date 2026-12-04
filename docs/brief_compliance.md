# SmartInbox: how the project meets the brief

The brief says the evaluation is about **how we think, how we arrive at the solution, and how intelligently we
use technology**, not only about what we build. This page checks each of the ten expectations honestly.

Status key: **Met** = done and visible in the app or docs. **Partly met** = the design is done but real-world
evidence is still needed. Nothing here is marked Met on the strength of synthetic data alone, unless it says so.

| # | The brief asks us to | Status | Evidence (where to look) | What is still open |
|---|---|---|---|---|
| 1 | Understand the business landscape | Met | App: Transformation, tab 1 (firm, key email processes, dependencies, challenges). `docs/business_notes.md` sections 1 and 2 | The firm is fictional and representative; a real organisation would replace the context |
| 2 | Engage with stakeholders | **Partly met** | App: Transformation, tab 2 (six stakeholders, influence and interest map, needs, engagement plan). `docs/stakeholder_engagement.md` (interview guide, survey, shadowing sheet) | **Real interviews are not done yet.** Pain points are labelled as hypotheses. Run the 5 interviews and record what people said |
| 3 | Diagnose the AS-IS | Met | App: Transformation, tab 3 (swimlane process map, pain points P1 to P6 with effect, root cause and KPI, lean waste view) | Time per step is not measured; shadowing one morning would add real numbers |
| 4 | Explore alternatives beyond automation | Met | App: Transformation, tab 4 (seven options including no change, two process redesigns, buying software, Gen-AI only; weighted scoring with a sensitivity check; manual vs automated task split; what would change our mind) | Scores are the team's judgement and are labelled as such |
| 5 | Define the TO-BE blueprint | Met | App: Transformation, tab 5 (TO-BE swimlane, each step linked to the pain points it removes, solution framework in seven layers, integration scope now and later) | None for the prototype |
| 6 | Make informed technology choices | Met | App: Transformation, tab 6 (selection matrix: options considered, chosen, complexity, cost, scalability, flexibility, why) | Ratings are judgement for this project size |
| 7 | Apply a technology selection strategy | Met | App: Transformation, tab 6 (five principles, scale path from prototype to firm-wide) | None |
| 8 | Use Gen-AI as an enabler, not the decision-maker | Met | Product: classic ML decides with reasons; Gen-AI only drafts replies on click; Review Queue; nothing is sent automatically. Process: `docs/decision_record.md` (who decided what, and why) | The student should be ready to explain each decision in the viva (questions at the end of the decision record) |
| 9 | Demonstrate business value | Met for design and synthetic measurement; **partly met** for real-world value | App: KPIs & Insights (proposed targets next to measured results, automation trade-off, time saved as a labelled estimate); Transformation, tab 7 (benefits, costs, risks, roadmap, implementation) | Time saved and user satisfaction need a pilot; accuracy on real email is unknown |
| 10 | Build a proof of concept | Met | The working app (seven pages), 600 synthetic emails, measured results, Gmail and Calendar integration on a test account, 187 automated tests, online demo | Live Gmail steps 7, 8, 14, 16 and 18 to 20 of the checklist are not yet run |

## The two gaps only the student can close

1. **Stakeholder interviews (criterion 2).** Five 20-minute conversations using `docs/stakeholder_engagement.md`.
   Record answers in the table there, then update the pain points in `smartinbox/business_case.py`
   (change "hypothesis" to "confirmed" only for what people actually said).
2. **Real-world value (criterion 9).** Only a pilot can measure time saved, satisfaction and accuracy on real
   email. The pilot plan is on the Transformation page, tab 7, and in `docs/business_notes.md`.

## Measured results quoted in the project (synthetic data)

All accuracy figures come from running the model on synthetic emails it never trained on
(`docs/model_results.md`). They show the model working as designed; they are probably optimistic and do not
show accuracy on a real inbox.
