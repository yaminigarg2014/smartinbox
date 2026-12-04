# SmartInbox: decision record

Why the solution looks the way it does. Each decision lists the options, the choice, the reason, and what
evidence would change it. This is how the project shows independent thinking: an AI coding assistant wrote
most of the code, but these decisions are the student's to own and defend.

## How Gen-AI was used in this project

| Activity | Who | Notes |
|---|---|---|
| Framing the problem and the scope | Student | Email overload for a client services team; synthetic data first |
| Setting the constraints | Student | No personal Gmail; a separate test account; nothing sent automatically; free tools |
| Proposing options and trade-offs | AI assistant and student | The assistant listed options; the student chose |
| Writing the code and tests | AI assistant | To the student's specification; every feature has automated tests |
| Accepting results | Student | Only when a test or a measurement backs the claim |
| Inside the product | Classic ML decides; Gen-AI drafts replies only on click | A person reviews unsure decisions and sends every reply |

## Decisions

### D1. Start with synthetic data, not a real inbox
- **Options:** the student's own Gmail; a colleague's inbox; synthetic data.
- **Chosen:** 600 synthetic emails for a fictional firm, plus a separate Gmail **test** account later.
- **Why:** no privacy risk, repeatable results, and a held-out answer key to measure accuracy.
- **Would change if:** a pilot with consented real email shows different accuracy (then retrain on real data).

### D2. A hybrid of rules and classic machine learning, not a language model, makes the decisions
- **Options:** rules only; classic ML only; language model only; hybrid.
- **Chosen:** transparent rules plus TF-IDF and logistic regression, with a points system for priority.
- **Why:** explainable (reasons shown for every email), measurable on a held-out set, the same answer every run,
  free and offline. Measured: the hybrid's accuracy equals or beats rules only and ML only for category, action
  and priority on both synthetic sets (`docs/model_results.md`).
- **Would change if:** accuracy on real email misses the targets; then add a language model only for the
  emails the classic model is unsure about.

### D3. A person checks whatever the model is unsure about
- **Options:** fully automatic; check everything; check only unsure cases.
- **Chosen:** a Review Queue for low-confidence emails and for every rule/model disagreement. Confidence bar 0.40,
  chosen by cross-validation on training emails only.
- **Why:** keeps the costly mistakes (a missed urgent email) with a person, while most routine emails are handled
  automatically. The KPIs page shows the measured trade-off at every setting.
- **Would change if:** the team lead decides a different balance of speed and safety; the bar is one setting.

### D4. Never send, delete or archive email
- **Options:** auto-reply; auto-archive; labels only.
- **Chosen:** only `SmartInbox/...` labels and `[SmartInbox]` calendar reminders, each after a preview and a typed
  confirmation. No send permission is even requested.
- **Why:** trust and accountability stay with the person; every change is reversible.
- **Would change if:** never for sending; archiving could be considered after a long, successful pilot.

### D5. Gen-AI only drafts replies, only on click
- **Options:** no Gen-AI; Gen-AI for everything; Gen-AI for drafting.
- **Chosen:** a free model through OpenRouter writes a draft when the person clicks; a template draft otherwise.
  The email is treated as data, not instructions; the draft is never sent.
- **Why:** writing is where Gen-AI adds most value at the lowest risk; the decision engine stays explainable.
- **Would change if:** cost, privacy rules or quality require another model; the model is a setting.

### D6. Streamlit, SQLite and the official Google APIs
- **Options:** React plus a server; low-code tools (Power Apps, Zapier); Apps Script; Streamlit.
- **Chosen:** Streamlit for the interface, SQLite for storage, Google's Python client for Gmail and Calendar.
- **Why:** free, fast to change, testable without a real account (fake services in tests), runs on a laptop so real
  email never leaves it. See the selection matrix on the Transformation page.
- **Would change if:** a team pilot needs shared data (then PostgreSQL and sign-in) or Outlook (Microsoft Graph).

### D7. Keep targets, measurements and estimates apart
- **Chosen:** every KPI shows its proposed target next to its measured result; time saved is an adjustable
  estimate; user satisfaction is marked "not measured".
- **Why:** the brief asks us not to invent results; a reader must always know what kind of number they see.

### D8. Learn from reviews, but a person adopts the new model
- **Chosen:** retrain with reviewed emails, measure before and after on emails the model never learned from,
  and let a person decide whether to use the new model.
- **Why:** improvement must be shown, not assumed.

### D9. Show the business thinking first
- **Chosen:** the app opens on the Transformation page (AS-IS, TO-BE, alternatives, technology, value) before the
  prototype pages, in a professional light design with large, readable text.
- **Why:** the brief values the thinking more than the build.

## Questions to be ready for in the viva

1. **Why not just use ChatGPT for everything?** Decisions need to be explainable, repeatable and measurable;
   Gen-AI is used where it is strong and low risk (drafting), with a person in charge.
2. **How do you know it works?** Held-out synthetic test set, a hand-written challenge set, baselines, and a
   typo stress test. On real email it is unproven until a pilot.
3. **What happens when the model is wrong?** Unsure emails go to a person; labels are reversible; nothing is sent.
4. **What did you choose not to automate, and why?** Sending replies, setting targets and the automation level,
   and team email norms.
5. **What would you do with another month?** Stakeholder interviews, then a 4-week pilot with 5 volunteers.
