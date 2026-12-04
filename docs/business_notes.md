# SmartInbox: business notes (digital transformation view)

Short notes for the MBA report. Any numbers below are either measured model results on
**synthetic** data (see `model_results.md`) or clearly labelled assumptions. The app's
**KPIs & Insights** page shows each KPI's proposed target next to its measured result; time saved
is shown only as an adjustable estimate, and user satisfaction is **not measured** (it needs a
user study).

## 1. Business problem
Knowledge workers receive a mixed stream of email: client requests, invoices,
meeting changes, customer complaints, personal messages and marketing. Reading and
sorting it by hand causes three problems:
- **Important requests get buried.** An escalation or an overdue invoice can sit beneath newsletters.
- **No consistent prioritisation.** Each person decides "urgent" differently, and does it differently on different days.
- **No view of commitments.** It is hard to see what needs a reply and by when, so replies are late.

## 2. Root causes
- Email clients sort by **time**, not by **importance or required action**.
- Built-in tabs (Primary/Promotions) separate marketing but do not show **priority, action or deadline**.
- Reply-by deadlines live in people's heads, not in a system that can remind them.
- Manual rules (filters) are brittle and need constant maintenance.

## 3. AS-IS process
1. Email arrives in the inbox (newest first).
2. The person scans subjects and senders, often several times a day.
3. They decide, in their head, what matters and what needs an answer.
4. Some emails are starred or left unread as a reminder.
5. Deadlines are remembered, or not. Follow-ups depend on memory.

## 4. TO-BE process with SmartInbox
1. SmartInbox reads new emails. In Gmail this is read-only until you confirm a write.
2. Each email is given a **category, priority, required action and reply-by deadline**,
   plus a plain-English **reason** and a **confidence** score.
3. Uncertain emails go to a **Review Queue**. A person confirms or corrects them. Every decision is logged.
4. After a **preview and a typed confirmation**, SmartInbox adds `SmartInbox/…` **labels in Gmail**,
   so the inbox can be filtered by priority, action or deadline.
5. Deadlines appear on a **Timeline** (Overdue, Due today, Upcoming) and, if confirmed, as
   **Google Calendar reminders**.
6. A **suggested reply draft** is offered. Nothing is ever sent automatically.

The human stays in control. SmartInbox suggests and organises; it does not act on the person's behalf.

## 5. Requirements

**Functional requirements** (what SmartInbox must do), all built:

| # | Requirement | Where in the app |
|---|---|---|
| F1 | Classify each email into one of six categories | Model Demo, Inbox |
| F2 | Give each email a priority (High/Medium/Low) with the points that caused it | Model Demo, Inbox |
| F3 | Detect the action needed (reply, follow-up, meeting, information, none) | Model Demo, Inbox |
| F4 | Work out a reply-by deadline and track it until done | Timeline |
| F5 | Explain every decision and show a confidence score | "Why did SmartInbox decide this?" |
| F6 | Send uncertain decisions to a person; log every confirmation and correction | Review Queue |
| F7 | Suggest a reply draft (template, or AI if a key is configured); never send it | Model Demo, Inbox |
| F8 | Label emails in Gmail and add deadlines to Google Calendar after a preview and typed confirmation | Gmail & Calendar |
| F9 | Show KPIs with proposed targets next to measured results | KPIs & Insights |
| F10 | Learn from reviews: retrain, measure before/after, let a person decide | Review Queue |

**Non-functional requirements** (how well it must do it):

| # | Requirement | How it is met |
|---|---|---|
| N1 | Safety: never send, delete or archive email | No send permission requested; only `SmartInbox/…` labels and `[SmartInbox]` events can be written |
| N2 | Privacy: works without real email | 600 synthetic emails; Gmail only on a separate test account; AI only on click |
| N3 | Explainability | Reasons, key words and priority points shown for every decision |
| N4 | Measurability and honesty | Held-out test set, hand-written challenge set, baselines; targets, measurements and estimates kept apart |
| N5 | Cost | Free tools and free AI model; runs on a normal laptop |
| N6 | Usability for non-experts | Double-click Windows scripts, step-by-step README, plain-English screens |
| N7 | Robustness | Typo stress test; template fallback when the AI is busy; Review Queue for unsure cases |
| N8 | Testability | 187 automated tests, including fake Google and fake AI services |

## 6. Stakeholders and the value they get

| Stakeholder | Interest | Value from SmartInbox | Involvement |
|---|---|---|---|
| Employee (inbox owner) | Less time sorting, nothing important missed | Priorities, deadlines, reply drafts, one Timeline | Uses it daily; reviews unsure emails |
| Team lead / manager | Faster responses to clients, visible workload | Overdue and pending-response views, KPIs | Sets targets; decides the automation level |
| Clients and colleagues (senders) | Timely, correct answers | Reply-by deadlines, High-priority recall 100% (synthetic) | Indirect |
| IT / security | Data protection, least privilege | Narrow Google scopes, account guard, no secrets in code, local data | Approves set-up and accounts |
| Compliance / data protection | Lawful use of email data | Synthetic data first; test account only; AI only on click | Reviews before any real pilot |
| Project sponsor (course / business owner) | Evidence the change is worth it | Measured results vs targets, costs, risks, pilot plan | Approves the pilot |

## 7. Alternatives considered
| Option | Pros | Cons | Decision |
|---|---|---|---|
| Keep manual sorting and Gmail filters | Free, familiar | Brittle, no priority or deadlines | Baseline (AS-IS) |
| Commercial email assistant (SaaS) | Polished | Paid, opaque, sends data to a vendor, hard to evaluate | Rejected for this project |
| Large language model (LLM) API only | Flexible understanding | Paid API key, results vary run to run, harder to measure, privacy concerns | Documented as a future extension |
| Google Apps Script | Runs inside Google | Needs real Gmail from day one, hard to test offline | Rejected |
| **Python + Streamlit + rules + classic ML** | Free, explainable, testable offline with synthetic data, runs on a laptop | Less flexible than an LLM; accuracy on real email unknown | **Chosen** |

## 8. Technology choice in one paragraph
A **hybrid** approach: transparent rules catch clear cases (meeting invites, ticket
numbers, unsubscribe footers, invoices). A TF-IDF + logistic regression model handles the
rest and gives a confidence score. A points-based priority score explains every decision.
Everything is free, runs offline, and can be measured on a held-out test set.
Streamlit gives a web interface in pure Python. SQLite stores results in a single file.
Gmail and Calendar access uses Google's official libraries with the narrowest scopes that
still allow labelling (`gmail.modify`, `calendar.events`). There is no permission to send email.

## 9. Risks and mitigations
| Risk | Mitigation in this version |
|---|---|
| Model is wrong on real email (only trained on synthetic data) | Confidence threshold and Review Queue; reasons shown; labels are additive and easy to remove |
| A High-priority email is labelled Low | Priority rules are tuned towards catching High (High recall 100% on the synthetic test and challenge sets, measured, synthetic only) |
| Wrong Google account connected | Account guard: SmartInbox refuses any address except the configured test account |
| Accidental changes to the mailbox | Preview first, typed confirmation, and only labels and `[SmartInbox]` calendar events can be written; never send, delete or archive |
| Privacy of email content | Runs locally; data stays in a local SQLite file; the online demo uses synthetic emails only; the optional AI draft sends one email to OpenRouter only when the user clicks the button |
| AI draft invents facts or is manipulated by the email ("prompt injection") | Prompt treats the email as data, forbids invented facts and placeholders; incomplete answers are rejected; the draft is never sent automatically |
| Secrets leaked | `credentials.json`, `token.json` and `.env` are excluded from Git |
| Over-reliance on automation | Suggestions only; replies are drafts; the person decides |

## 10. Costs (assumptions, December 2026)
| Item | Cost |
|---|---|
| Python, Streamlit, scikit-learn, SQLite, pandas | Free (open source) |
| GitHub public repository | Free |
| Streamlit Community Cloud demo | Free tier (check current limits) |
| Gmail and Google Calendar APIs at this volume | Free within normal quota |
| AI reply drafts (optional) | Free OpenRouter model: £0 (shared free quota, about 50 requests/day); a paid model would cost fractions of a penny per draft |
| Main real cost | People's time: set-up (about 1 to 2 hours) and reviewing uncertain emails |

## 11. Limitations and next steps
- Accuracy figures are measured on **synthetic** data and are likely optimistic. A real
  pilot would need a labelled sample of real (consented) emails.
- The deadline detector uses simple patterns and will miss unusual wording.
- Retraining from Review Queue decisions works on demand (measured first, adopted by a person), but an adopted model is not yet saved between app restarts.
- Possible extensions: Outlook/Microsoft 365 support and a team-shared view of the Review Queue.
