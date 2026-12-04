# SmartInbox: Project Report

**From inbox overload to a managed workflow**
MBA Business Digital Transformation project · 4 December 2026

| | |
|---|---|
| Live demo (synthetic data) | <https://smartinbox-2skhomhup5wsa7njdlftjz.streamlit.app/> |
| Code and documents | <https://github.com/yaminigarg2014/smartinbox> |
| 3-minute video (AS-IS to TO-BE, voice-over) | [docs/video/smartinbox_as_is_to_be.mp4](video/smartinbox_as_is_to_be.mp4) |
| Video script | [docs/video_script.md](video_script.md) |
| Brief compliance checklist | [docs/brief_compliance.md](brief_compliance.md) |
| Decision record and viva questions | [docs/decision_record.md](decision_record.md) |
| Stakeholder interview kit | [docs/stakeholder_engagement.md](stakeholder_engagement.md) |
| Full model results | [docs/model_results.md](model_results.md) |

> **How to read the numbers in this report.** Every figure is one of three kinds, and it is always labelled:
> a **proposed target** (our assumption of "good enough"), a **measured result** (from running the model on
> synthetic emails it never trained on), or an **estimate** (a calculation from stated assumptions). Nothing
> here has been measured on a real inbox yet; that is the purpose of the pilot in section 9.

---

## Contents

- [Executive summary](#executive-summary)
- [How this report answers the brief](#how-this-report-answers-the-brief)
- [1. Business landscape](#1-business-landscape)
- [2. Stakeholder engagement](#2-stakeholder-engagement)
- [3. AS-IS diagnosis](#3-as-is-diagnosis)
- [4. Alternatives beyond automation](#4-alternatives-beyond-automation)
- [5. TO-BE blueprint](#5-to-be-blueprint)
- [6. Informed technology choices](#6-informed-technology-choices)
- [7. Technology selection strategy](#7-technology-selection-strategy)
- [8. Gen-AI as an enabler, not the decision-maker](#8-gen-ai-as-an-enabler-not-the-decision-maker)
- [9. Business value](#9-business-value)
- [10. Proof of concept](#10-proof-of-concept)
- [11. User experience and design](#11-user-experience-and-design)
- [12. Video walkthrough](#12-video-walkthrough)
- [13. Limitations and open gaps](#13-limitations-and-open-gaps)
- [14. Next steps](#14-next-steps)
- [15. Viva preparation](#15-viva-preparation)
- [Appendix A. Running the project](#appendix-a-running-the-project)
- [Appendix B. Glossary](#appendix-b-glossary)

---

## Executive summary

**The problem.** In a professional services firm, client work is coordinated through email. One inbox mixes
urgent client requests, invoices, meeting changes, complaints, approvals and a large amount of noise. Today the
inbox owner sorts it by hand, several times a day, decides urgency in their head and keeps reply deadlines in
memory. Replies go out late, clients chase, and managers only hear about delays when someone complains. We
describe this as six pain points (P1 to P6), with one root cause: **priorities and commitments live in people's
heads, not in a shared process.**

**What we considered.** Automation was only one option. We scored seven alternatives, including doing nothing,
two pure process redesigns (a team email charter; a shared mailbox with a triage rota), buying a helpdesk tool,
buying a commercial AI assistant, and letting a large language model decide everything.

**What we chose.** A **process redesign supported by a hybrid SmartInbox**: explainable rules plus classic
machine learning classify every email (category, priority, action, reply-by deadline) with reasons and a
confidence score. Confident emails are labelled and scheduled automatically; unsure ones go to a **Review Queue**
where a person decides. Gen-AI only drafts a reply when someone asks, and **nothing is ever sent automatically**.
The team lead sets the automation level and reviews the KPIs weekly. It scored highest (4.20 out of 5) and still
wins with equal weights (4.17 against 3.50 for the next option).

**What we built.** A working prototype with seven pages, 600 synthetic emails, measured results, an optional
Gmail and Google Calendar connection for a separate test account, an online demo and 187 automated tests.

**What we measured (synthetic data).** On emails it never trained on, the model caught **100% of High-priority
emails** in both test sets, handled **81.7%** (test set) and **71.4%** (challenge set) of emails automatically,
and reached 81.1% / 85.7% category accuracy and 93.1% / 88.1% priority accuracy. Action accuracy on the hardest,
hand-written emails (78.6%) is **below its 85% target**, and we report that openly. 6 of the 10 KPIs meet their
target on the measurements available; the rest need a pilot.

**What is still open.** Real stakeholder interviews (criterion 2) and real-world value (criterion 9). Both have a
ready plan: five 20-minute interviews, then a four-week pilot with five volunteers.

---

## How this report answers the brief

The brief says the evaluation is about how we think, how we arrive at the solution and how intelligently we use
technology, not only about what we build. This table checks each expectation honestly.

| # | The brief asks us to | Status | Where in this report | Where in the app |
|---|---|---|---|---|
| 1 | Understand the business landscape | Met | Section 1 | Transformation, tab 1 |
| 2 | Engage with stakeholders | **Partly met**: map, needs and interview kit done; real interviews not yet done | Section 2 | Transformation, tab 2 |
| 3 | Diagnose the AS-IS | Met | Section 3 | Transformation, tab 3 |
| 4 | Explore alternatives beyond automation | Met | Section 4 | Transformation, tab 4 |
| 5 | Define the TO-BE blueprint | Met | Section 5 | Transformation, tab 5 |
| 6 | Make informed technology choices | Met | Section 6 | Transformation, tab 6 |
| 7 | Apply a technology selection strategy | Met | Section 7 | Transformation, tab 6 |
| 8 | Use Gen-AI as an enabler, not the decision-maker | Met | Section 8 | Model Demo, Review Queue; Transformation, tab 6 |
| 9 | Demonstrate business value | Met for design and synthetic measurement; **partly met** for real-world value | Section 9 | KPIs & Insights; Transformation, tab 7 |
| 10 | Build a proof of concept | Met | Section 10 | Model Demo, Inbox, Review Queue, Timeline, KPIs & Insights, Gmail & Calendar |

---

## 1. Business landscape

### The organisation

Meridian Advisory is a **fictional but representative** mid-sized professional services firm. Client services
managers such as Alex Morgan sit between clients, internal experts, finance and leadership, and almost all of
that coordination runs through email. The same inbox carries client requests, invoices, meeting changes,
complaints, internal approvals and a large amount of noise.

We use a fictional firm on purpose: it lets us show the whole method (diagnosis, options, design, measurement)
without exposing anyone's real email. A real organisation would replace this context with its own.

### Key processes that run on email

| Type | Process | Why it matters |
|---|---|---|
| Core process | Client service requests | Clients ask for reports, changes and answers. Speed and accuracy drive satisfaction and renewals. |
| Cash flow | Billing and collections | Invoices, payment reminders and disputes arrive by email. Slow answers delay payment. |
| Coordination | Meetings and scheduling | Invitations, reschedules and agenda changes need a quick, correct response. |
| Risk | Escalations and complaints | Support issues and unhappy clients need same-day attention from the right person. |
| Internal | Approvals and updates | Colleagues and leadership send approvals, FYIs and requests that compete for attention. |
| Noise | Newsletters and promotions | Marketing and automated notifications fill the same list and hide what matters. |

### Dependencies

| Dependency | What it means for the solution |
|---|---|
| Mailbox and calendar | Google Workspace (Gmail and Google Calendar). Microsoft 365 would need a different connector. |
| People | The inbox owner decides and replies; the team lead sets service targets; IT approves access. |
| Other systems | CRM and finance systems hold client and invoice data. Out of scope for this version. |
| Rules and policy | Data protection and IT security policies limit what may read or store email. |

### Challenges

| Challenge | What it looks like |
|---|---|
| Volume and mixed importance | Urgent client emails sit in the same list as newsletters. |
| No shared idea of 'urgent' | Each person prioritises differently, and differently each day. |
| Commitments live in memory | Nobody can see what needs a reply and by when. |
| Little visibility for managers | Delays are found when the client complains. |

### The synthetic inbox

The prototype uses **600 synthetic emails** written to resemble Alex Morgan's inbox over two weeks, using made-up
people and reserved `.example` domains only. It is designed, not measured from a real firm, so the mix below is
an assumption.

| Category | Share | | Priority | Share |
|---|---|---|---|---|
| Work | 25% | | High | 17.2% |
| Promotions | 25% | | Medium | 25.0% |
| Meetings | 15% | | Low | 57.8% |
| Customer Support | 13% | | | |
| Finance | 12% | | **Needs a response** | **47.0%** |
| Personal | 10% | | | |

About one email in ten is deliberately ambiguous or messy (for example "URGENT last chance sale", a complaint from
a key client, a meeting about an invoice, typos, forwards and short replies), so the model is tested on hard
cases and not only on clean ones.

---

## 2. Stakeholder engagement

### Who is affected, and how much they matter

Influence and interest are the team's judgement on a 1 to 5 scale. The pain points are **working hypotheses**
from the brief and desk research, not interview findings (see "Status" below).

| Stakeholder | Role | Influence | Interest | Quadrant | Pain points (hypothesis) | Needs and expectations | How engaged |
|---|---|---|---|---|---|---|---|
| Client services manager (inbox owner) | Primary user | 4 | 5 | Manage closely | Important requests buried; scanning the inbox many times a day; forgotten follow-ups | See what matters first, with deadlines; stay in control of every reply | Co-design and pilot user |
| Team lead / head of client services | Sponsor | 5 | 5 | Manage closely | No view of pending or overdue responses; hears about delays from clients | Response-time visibility; fair workload; evidence before rollout | Sets targets and the automation level |
| Clients (senders) | Receive the service | 5 | 4 | Manage closely | Slow or missed replies; having to chase | Timely, correct answers | Indirect: response-time KPI and feedback |
| Finance team | Owns billing | 3 | 3 | Monitor | Invoice queries and disputes wait in personal inboxes | Finance emails flagged and answered on time | Consulted on Finance rules |
| IT and security | Approves access | 5 | 3 | Keep satisfied | Unapproved tools; email data leaving the firm | Least privilege, no automatic sending, audit trail, no secrets in code | Approves accounts and permissions |
| Compliance / data protection | Guards personal data | 4 | 2 | Keep satisfied | AI tools processing personal data without a lawful basis | Synthetic data first; consent for any real pilot; AI only on request | Reviews before any real-email pilot |

**Reading the map.** The inbox owner, the team lead and clients sit in *Manage closely*: they feel the pain and
decide whether the change succeeds. IT and compliance sit in *Keep satisfied*: they can stop the project, so the
design starts from their concerns (least privilege, no automatic sending, synthetic data first, consent before
any real pilot). Finance is *Monitor*, consulted on the Finance rules.

### How we engage them

| Method | What it involves |
|---|---|
| Interviews | Five 20-minute conversations: two inbox owners, a team lead, finance, IT |
| Shadowing | Watch one morning of email triage and time each step |
| Survey | Five questions on time spent, missed emails and trust in automation |
| Co-design | Users decide what goes to the Review Queue and what the labels say |
| Pilot feedback | Weekly check-ins and a usability survey after four weeks |

The full kit (interview guide by stakeholder, survey, shadowing sheet and a findings table) is in
[docs/stakeholder_engagement.md](stakeholder_engagement.md).

### Status

**Real interviews have not been done yet.** This is the main open gap against the brief. The plan is ready: run
the five interviews, record what people said, then update the pain points (keep what was confirmed, change what
was contradicted, add what was new). A pain point should only be called "confirmed" if someone actually said it.

---

## 3. AS-IS diagnosis

### The AS-IS process

How an email is handled **today**. Every step is manual.

![AS-IS process map](screenshots/as_is_map.png)

```mermaid
flowchart TB
  subgraph S["Sender (client, colleague, vendor)"]
    a1([Email sent])
    a7([Waits, chases, escalates])
  end
  subgraph O["Inbox owner (client services manager)"]
    a2[P1 Lands in one long list]
    a3[P2 Scan subjects again and again]
    a4[P3 Decide urgency in your head]
    a5[P4 Star it or leave it unread]
    a6[P5 Reply when remembered]
  end
  subgraph T["Team lead"]
    a8[P6 Hears about delays late]
  end
  a1 --> a2 --> a3 --> a4 --> a5 --> a6 --> a7
  a7 -- escalation --> a8
```

| Step | Who | What happens | Pain point |
|---|---|---|---|
| Email sent | Sender (client, colleague, vendor) | Request, invoice, complaint, invite or newsletter |  |
| Lands in one long list | Inbox owner (client services manager) | Sorted by time, not by importance | P1 |
| Scan subjects again and again | Inbox owner (client services manager) | Several passes a day; constant context switching | P2 |
| Decide urgency in your head | Inbox owner (client services manager) | No shared rule; differs by person and by day | P3 |
| Star it or leave it unread | Inbox owner (client services manager) | The reply-by deadline lives in memory | P4 |
| Reply when remembered | Inbox owner (client services manager) | Often late; every reply written from scratch | P5 |
| Waits, chases, escalates | Sender (client, colleague, vendor) | Chasers add even more email |  |
| Hears about delays late | Team lead | No view of what is pending or overdue | P6 |

### Pain points, root causes and how each will be tracked

| # | Pain point | Effect on the business | Root cause | TO-BE response | KPI that tracks it |
|---|---|---|---|---|---|
| P1 | Important emails buried | Slow answers to clients; missed escalations | The inbox sorts by time | Priority score, labels and a High-priority view | High-priority recall (target 95% or more) |
| P2 | Repeated scanning | Hours lost to sorting; context switching | No triage step | Automatic triage; only unsure emails go to a person | Automation rate (target 70% or more); triage time saved (estimate) |
| P3 | Inconsistent urgency | Unpredictable service quality | Judgement stays in people's heads | One transparent points system, with reasons | Priority accuracy (target 85% or more) |
| P4 | Deadlines in memory | Forgotten commitments | No system of record for replies | Reply-by deadline, Timeline and calendar reminder | Pending-response visibility (target 100%) |
| P5 | Late replies written from scratch | Chasers, rework, unhappy clients | No reminders and no drafts | Timeline plus reply drafts; a person edits and sends | Overdue count; response time (pilot) |
| P6 | No manager visibility | Problems found only after complaints | No shared data | KPI page with overdue, pending and review figures | KPIs reviewed weekly by the team lead |

### Where the waste is (lean view)

| Lean waste | Where it shows up | Effect |
|---|---|---|
| Waiting | Replies wait in memory | Work sits idle until someone remembers it. |
| Over-processing | The same email read many times | Each scan repeats the same judgement. |
| Defects and rework | Missed requests cause chasers | Every miss creates more email and more work. |
| Motion | Switching between tools | Inbox, calendar and notes are checked separately. |

### The diagnosis

The root cause is **not a lack of software**. The inbox sorts by time, judgement about urgency stays in people's
heads, and there is no system of record for who owes whom a reply by when. So the fix has to change the process
(a triage step, a shared priority rule, a record of deadlines, a weekly review) and only then use technology to
make that process cheap to run.

---

## 4. Alternatives beyond automation

### Criteria and weights

| Criterion | Weight | Meaning |
|---|---|---|
| Impact | 30% | Fixes pain points P1 to P6 |
| Privacy | 20% | Privacy and risk |
| Cost | 15% | Money and effort |
| Explainable | 15% | Can be explained and measured |
| Adoption | 10% | Ease of adoption |
| Scale | 10% | Scalability |

Impact carries the most weight because the point of the change is to remove the pain points. Privacy comes second
because the solution reads email, and IT and compliance can stop the project.

### The seven options, scored (1 to 5, 5 = best)

| Option | Type | Impact | Privacy | Cost | Explainable | Adoption | Scale | Weighted score | Equal weights | Main trade-off |
|---|---|---|---|---|---|---|---|---|---|---|
| A7. Process redesign plus hybrid SmartInbox | Redesign + build (chosen) | 4 | 4 | 5 | 5 | 4 | 3 | 4.20 | 4.17 | Explainable and free; accuracy on real email still to prove |
| A2. Team email charter only | Process redesign | 2 | 5 | 5 | 3 | 3 | 3 | 3.40 | 3.50 | Subject tags and reply norms help, but clients will not follow them |
| A1. Keep manual triage and Gmail filters | No change | 1 | 5 | 5 | 3 | 5 | 2 | 3.20 | 3.50 | Free and familiar, but nothing changes |
| A4. Helpdesk ticketing tool | Buy software | 3 | 4 | 2 | 4 | 2 | 4 | 3.20 | 3.17 | Strong for support emails, too heavy for a mixed inbox |
| A5. Commercial AI email assistant | Buy software | 4 | 2 | 2 | 2 | 4 | 5 | 3.10 | 3.17 | Polished, but paid per user, opaque and data goes to a vendor |
| A6. Large language model decides everything | Build with Gen-AI | 4 | 2 | 3 | 2 | 3 | 4 | 3.05 | 3.00 | Flexible, but answers vary, cost per email, hard to audit |
| A3. Shared mailbox with a triage rota | Process redesign | 3 | 3 | 2 | 4 | 3 | 1 | 2.80 | 2.67 | Clear ownership, but costs a person's time every day |

**Sensitivity check.** With equal weights the ranking at the top does not change: the chosen option scores 4.17,
the next best 3.50. So the choice is not an artefact of the weights we picked. The scores themselves are the
team's judgement and are labelled as such.

### Why the chosen option wins

- **Process redesign alone (A2, A3) is not enough.** A team charter cannot make clients use subject tags, and a
  triage rota costs a person's time every day and does not scale.
- **Buying software (A4, A5) fits badly.** A helpdesk tool suits pure support queues, not a mixed inbox; a
  commercial AI assistant is paid per user, opaque, and sends email data to a vendor.
- **A language model deciding everything (A6)** gives answers that vary between runs, costs money per email and
  is hard to audit, which is a poor fit for decisions a manager must be able to explain.
- **A7 combines the process fixes with a cheap, explainable tool**, keeps a person in charge of every reply,
  and can be measured before anyone relies on it.

### What stays manual and what is automated

| Task | AS-IS | TO-BE | Why |
|---|---|---|---|
| Read and sort every email | Person | SmartInbox | Repetitive and rule-like; can be measured |
| Category and priority when the model is confident | Person | SmartInbox, with reasons | Consistent, explainable, checked on test emails |
| Category and priority when the model is unsure | Person | Person (Review Queue) | Needs judgement and accountability |
| Remember reply-by deadlines | Memory | SmartInbox Timeline and Calendar | Systems remember better than people |
| Write the reply | Person, from scratch | Draft by template or AI; person edits | Faster writing; the person owns tone and facts |
| Send the reply | Person | Person, always | Never automated: trust, accountability, client relationship |
| Set targets and the automation level | Nobody | Team lead | A business decision, not a technical one |
| Agree team email norms (subject tags, reply times) | Nobody | The team | Some fixes are not technology |

The last two rows are the point of "beyond automation": setting targets and agreeing team email norms are
business decisions, not technology.

### What would change our mind

- If the pilot shows accuracy on real email below the targets, add a language model only for the emails the classic model is unsure about (A6 as a fallback), and measure again.
- If support emails dominate the volume, move them to a ticketing tool (A4) and keep SmartInbox for the rest.
- If clients and colleagues adopt subject tags, the charter (A2) does more of the work and the model less.

---

## 5. TO-BE blueprint

### The TO-BE process

How an email is handled **with SmartInbox**. Routine work is automated, a person decides whenever the model is
unsure, and the team lead owns the targets.

![TO-BE process map](screenshots/to_be_map.png)

```mermaid
flowchart TB
  subgraph S["Sender"]
    t1([Email sent])
    t8([Gets a timely answer])
  end
  subgraph A["SmartInbox (automated)"]
    t2["Read and analyse: fixes P1 P3"]
    t3{"Confidence check: fixes P2"}
    t4["Label and schedule: fixes P4"]
    t6["Draft a reply: fixes P5"]
  end
  subgraph H["Inbox owner (human in the loop)"]
    t5[Review Queue]
    t7[Edit and send]
  end
  subgraph L["Team lead"]
    t9[Sets the automation level]
    t10["Reviews KPIs weekly: fixes P6"]
  end
  t1 --> t2 --> t3
  t9 -- sets the bar --> t3
  t3 -- confident --> t4
  t3 -- not sure --> t5
  t5 --> t4 --> t6 --> t7 --> t8
```

| Step | Who | What happens | Removes |
|---|---|---|---|
| Email sent | Sender | The same emails as today |  |
| Read and analyse | SmartInbox (automated) | Category, priority, action and reply-by deadline, with reasons | P1 P3 |
| Confidence check | SmartInbox (automated) | Rules and model agree, and confidence is high enough? | P2 |
| Sets the automation level | Team lead | How sure SmartInbox must be to act alone |  |
| Label and schedule | SmartInbox (automated) | Gmail labels, Timeline and calendar reminder | P4 |
| Review Queue | Inbox owner (human in the loop) | Confirm or correct; each decision is logged and teaches the model |  |
| Draft a reply | SmartInbox (automated) | Template, or AI on click; never sent automatically | P5 |
| Edit and send | Inbox owner (human in the loop) | From the person's own email program |  |
| Reviews KPIs weekly | Team lead | Overdue, pending, automation and review rates | P6 |
| Gets a timely answer | Sender | Fewer chasers, better experience |  |

Every AS-IS pain point has a TO-BE step that removes it, and a KPI that shows whether it worked (an automated
test checks this link, so the design and the app cannot drift apart).

### Solution framework (seven layers)

| Layer | Components |
|---|---|
| Sources | Synthetic inbox of 600 emails for the demo; a separate Gmail test account (read-only fetch) on the laptop. |
| Intelligence | Transparent rules plus a TF-IDF and logistic regression model for category and action; a points system for priority; date patterns for reply-by deadlines; a confidence score and reasons for every decision. |
| Human control | Review Queue for unsure emails; preview and typed confirmation before any write; account guard that only accepts the test account. |
| Workflow | Inbox views and filters, Timeline of deadlines, reply drafts (template, or AI on click), learning from reviews (retrain, compare, a person adopts). |
| Integrations | Gmail labels under SmartInbox/, Google Calendar events marked [SmartInbox], OpenRouter for optional AI drafts. |
| Data and governance | SQLite file on the laptop, a log of every human decision, no secrets in code, synthetic data first, nothing ever sent, deleted or archived. |
| Insight | KPIs page: proposed targets next to measured results, automation trade-off, time-saved estimate. |

### Architecture

```
 Synthetic CSV ──┐                                         ┌─▶ Streamlit pages
                 ├─ email source ─▶ analysis pipeline ─▶ SQLite ─┤   Transformation · Model Demo · Inbox
 Gmail test acct ┘                  category · action          │   Review Queue · Timeline · KPIs
                                    priority · deadline        ├─▶ Gmail labels   (preview, then confirm)
                                                               └─▶ Calendar events (preview, then confirm)
```

Everything runs in one Python process; SQLite is the shared store. The one-time Google sign-in is a separate
script, so the web app only reads a saved token.

### Integration scope

| Now (in this version) | Later, or never |
|---|---|
| Gmail: read emails and add or remove SmartInbox labels (test account) | Sending, deleting or archiving email (never) |
| Google Calendar: create [SmartInbox] reminders with no attendees | Outlook / Microsoft 365 (later, through Microsoft Graph) |
| OpenRouter: one email sent only when the person clicks Draft with AI | CRM and finance systems (later, for client context) |
|  | A shared team queue and single sign-on (pilot phase) |

### Safety rules (designed in, and tested)

- **Never sends, deletes or archives email.** The app does not even ask for permission to send.
- In Gmail it only adds or removes `SmartInbox/...` labels. In Calendar it only creates `[SmartInbox]` reminders
  with no guests and no invitations.
- **Preview first, typed confirmation second**, for every write.
- **Account guard:** only the configured test account is accepted, at sign-in, at every connection and in the
  typed confirmation.
- Secrets (`credentials.json`, `token.json`, `.env`) stay on the laptop and are never uploaded.
- Every human decision in the Review Queue is logged.

---

## 6. Informed technology choices

Each layer lists the options we considered, what we chose, and how it rates on the four factors the brief names:
complexity, cost, scalability and flexibility. Ratings are the team's judgement for a project of this size.

| Layer | Options considered | Chosen | Complexity | Cost | Scalability | Flexibility | Why |
|---|---|---|---|---|---|---|---|
| User interface | Streamlit; React web app; Power Apps (low-code) | Streamlit | Low | Free | Medium | Medium | Pure Python, quick to change, free hosting for the demo; React only if it becomes a product |
| Decision engine | Rules plus classic ML; language model only; SaaS assistant | Rules + TF-IDF logistic regression | Low | Free | High | Medium | Explainable, measurable on held-out emails, same answer every run, runs offline in milliseconds |
| Gen-AI | None; language model for everything; language model for drafts only | Drafts only, on click | Low | Free model | Medium | High | Writing is where Gen-AI helps most; decisions stay explainable; a person sends |
| Storage | SQLite; PostgreSQL; Google Sheets | SQLite | Low | Free | Low | Medium | No server or password for a prototype; move to PostgreSQL for a shared team queue |
| Email and calendar | Gmail and Calendar APIs; Apps Script; Zapier or Make | Official Google APIs | Medium | Free within quota | High | High | Least-privilege permissions, testable with fakes, no per-task fees |
| Hosting | Laptop plus Streamlit Community Cloud; cloud server; company server | Laptop for real email; Community Cloud for the synthetic demo | Low | Free | Low | Medium | Real email never leaves the laptop; the public demo holds only synthetic data |
| Quality | Manual checks; automated tests with fake services | pytest with fake Google and AI services | Medium | Free | High | High | Every feature is checked in about two minutes, without a real account |

**The two weakest ratings are deliberate.** SQLite and laptop hosting do not scale, but they keep real email on
the laptop and need no server or password for a prototype. The scale path in section 7 shows what replaces them.

---

## 7. Technology selection strategy

### Five principles

| # | Principle | What it means in practice |
|---|---|---|
| 1 | Business need first | Each component must fix a named pain point (P1 to P6), not just look clever. |
| 2 | Simplest thing that can be measured | Explainable rules and classic ML first; add complexity only where it earns its place. |
| 3 | Privacy by design | Synthetic data first, a separate test account, least privilege, nothing sent automatically. |
| 4 | Free and swappable | Open source and standard formats: SQLite to PostgreSQL, Gmail to Microsoft Graph, any AI model. |
| 5 | Gen-AI where it is low risk | Drafting text with a person in charge, not making decisions. |

### How it would scale

| Stage | What changes |
|---|---|
| Prototype (now) | One laptop, synthetic data and a test account; free. |
| Pilot (5 to 20 users) | Same code; PostgreSQL for a shared review queue; sign-in; weekly KPI review. |
| Firm-wide | Hosted service; Gmail push notifications or Microsoft Graph; single sign-on; central retraining and monitoring. |

The code is written so each piece can be swapped without a rewrite: SQLite to PostgreSQL, Gmail to Microsoft
Graph (Outlook), and any AI model behind the same "draft a reply" function.

---

## 8. Gen-AI as an enabler, not the decision-maker

### In the product: AI drafts, people decide

- **Decisions are made by classic machine learning and rules**, with reasons a person can check ("No rule
  matched; model is 72% confident. Key words: 'client', 'need', 'summary'"), the same answer every run, and
  accuracy measured on held-out emails.
- **Gen-AI only drafts a reply, and only when the person clicks "Draft with AI".** The email is treated as data,
  not instructions. The draft is shown for editing; it is never sent. If the AI service is busy or no key is set,
  a template draft is shown instead, so the app works fully without Gen-AI.
- **A person reviews whatever the model is unsure about** (the Review Queue), and the team lead decides how sure
  the model must be before it acts alone.

### In the project: AI was an assistant, not the architect

An AI coding assistant wrote most of the code, to the student's specification. The student framed the problem,
set the constraints (synthetic data first, a separate test account, never send email, free tools), chose between
the options in sections 4 and 6, and accepted a result only when a test or a measurement backed it.

| Activity | Who |
|---|---|
| Framing the problem and the scope | Student |
| Setting the constraints | Student |
| Proposing options and trade-offs | AI assistant and student; the student chose |
| Writing the code and tests | AI assistant, to the student's specification |
| Accepting results | Student, only when a test or measurement backs the claim |
| Inside the product | Classic ML decides; Gen-AI drafts replies only on click; a person sends |

### The key decisions (full record in [docs/decision_record.md](decision_record.md))

| # | Decision | Why | What would change it |
|---|---|---|---|
| D1 | Start with synthetic data, not a real inbox | No privacy risk, repeatable, a held-out answer key | A consented pilot showing different accuracy |
| D2 | Hybrid of rules and classic ML makes the decisions | Explainable, measurable, same answer every run, free and offline | Real accuracy below target: add a language model only for unsure emails |
| D3 | A person checks whatever the model is unsure about | Keeps the costly mistakes with a person | The team lead choosing a different speed and safety balance |
| D4 | Never send, delete or archive email | Trust and accountability stay with the person | Never for sending |
| D5 | Gen-AI only drafts replies, only on click | Most value at the lowest risk | Cost, privacy rules or quality |
| D6 | Streamlit, SQLite and the official Google APIs | Free, fast to change, testable without a real account | A team pilot needing shared data or Outlook |
| D7 | Keep targets, measurements and estimates apart | Never invent results | Not expected to change |
| D8 | Learn from reviews, but a person adopts the new model | Improvement must be shown, not assumed | Not expected to change |
| D9 | Show the business thinking first | The brief values thinking over the build | Not expected to change |

---

## 9. Business value

### Expected benefits and how each is measured

| For | Benefit | How it is measured |
|---|---|---|
| Clients | Faster, more reliable replies | Measured by the overdue count now and response time in a pilot. |
| Risk | Nothing urgent missed | High-priority recall, target 95% or more. |
| Productivity | Less time sorting | Automation rate, target 70% or more; time saved is an estimate until a pilot times it. |
| Consistency | One way to prioritise | Priority accuracy, target 85% or more. |
| Management | Visibility of commitments | Pending-response visibility, target 100%. |
| Trust | People stay in control | Review rate and user satisfaction (target 4 out of 5 in a pilot). |

### KPI scorecard: proposed targets against measured results (synthetic data)

| KPI | Why it matters | Proposed target | Measured: test set | Measured: challenge set | Status |
|---|---|---|---|---|---|
| Category accuracy | Emails filed in the right place | 80% or more | 81.1% | 85.7% | Met on both sets |
| Action accuracy | Knowing what each email needs from you | 85% or more | 97.1% | 78.6% | Met on test set only |
| Priority accuracy | Attention goes to what matters | 85% or more | 93.1% | 88.1% | Met on both sets |
| High-priority recall | Urgent emails are not missed | 95% or more | 100% | 100% | Met on both sets |
| High-priority precision | "High" is not over-used | 75% or more | 83.9% | 80.0% | Met on both sets |
| Automation rate | Emails handled without a person checking | 70% or more | 81.7% | 71.4% | Met on both sets |
| Pending-response visibility | Every email needing a reply has a deadline | 100% | 100% (of 287 emails) | | Met |
| Triage time saved | Time back for client work | 40% or more | Estimate: 57.2% | | Estimate only, not measured |
| User satisfaction | People actually adopt the new process | 4.0 out of 5 | | | Not measured, needs a user study |
| Gmail and Calendar on a real account | The automation works outside the demo | All checklist steps | Steps 1 to 6, 9 to 13, 15, 17 passed (reported by the project owner) | | Partly verified |

**6 of the 10 KPIs meet their target on the measurements we have.** Action accuracy on the hand-written challenge
set misses its target. Those 42 emails were written by hand to be harder and more varied than the generated
ones, so this is the more realistic of the two figures, and improving it is a goal for the pilot. Time saved, satisfaction and real-account behaviour need a pilot.

### The automation trade-off (measured, test set)

The confidence the model needs before it acts alone is a business decision for the team lead. Raising it sends
more emails to a person (safer, more work); lowering it automates more (faster, more unchecked mistakes).

| Confidence needed | Handled automatically | Correct when automatic | Unchecked mistakes per 100 emails |
|---|---|---|---|
| 0.30 | 93.1% | 84.0% | 14.9 |
| **0.40 (app setting)** | **81.7%** | **84.6%** | **12.6** |
| 0.50 | 67.4% | 89.8% | 6.9 |
| 0.60 | 55.4% | 100.0% | 0.0 |

The app's 0.40 was chosen by cross-validation on training emails only. The KPIs & Insights page has a slider to
explore this trade-off live.

### Time saved: an estimate, not a measurement

With these **assumptions** (changeable with sliders on the KPIs page): 80 emails per person per day, 1.0 minute
per email today to read, judge and remember the deadline, 0.3 minutes per email SmartInbox labels confidently,
and 1.0 minute per email sent to the Review Queue, plus the **measured** automation rate of 81.7%:

| | Minutes per day |
|---|---|
| Triage today | 80 |
| With SmartInbox | 34 |
| **Estimated saving** | **46 (57%), about 16 hours per person per month** |

This is the number most likely to be challenged, which is why it is labelled an estimate everywhere. The pilot
measures it by timing the same people for one week without and one week with SmartInbox.

### Costs

| Item | Cost |
|---|---|
| Software and hosting | Free: open-source tools, free demo hosting, Google APIs within quota, free AI model. |
| Set-up | About 1 to 2 hours per person (assumption). |
| Running | Reviewing unsure emails; the KPIs page shows how many per 100. |
| Paid upgrade if needed | A paid AI model costs a fraction of a penny per draft (assumption). |

### Main risks and how they are handled

| Risk | Mitigation |
|---|---|
| Wrong on real email (trained on synthetic data) | Review Queue, confidence threshold, reasons, labels easy to remove |
| An urgent email marked Low | Priority rules tuned to catch High; High-priority recall tracked |
| Privacy of email content | Runs on the laptop; synthetic demo online; AI only on click |
| Over-reliance on automation | Drafts only; a person sends; the team lead sets the automation level |
| Low adoption | Co-design with users, a 30-minute training, team champions, visible quick wins |

### Roadmap

| Phase | Name | What happens |
|---|---|---|
| Phase 0 · done | Proof of concept | Working prototype on synthetic data, measured against targets, online demo, 187 automated tests. |
| Phase 1 · 4 weeks | Pilot | 5 volunteers with consent; one week without and one week with SmartInbox; interviews; measure time saved, satisfaction and real accuracy. |
| Phase 2 · 2 to 3 months | Team rollout | Shared review queue, sign-in, Outlook if needed, weekly KPI review, training and champions. |
| Phase 3 | Scale or stop | Go or no-go on measured results against the targets; then retraining and governance. |

### Implementation considerations

- **Change management:** present SmartInbox as an assistant, not a replacement; start with volunteers; share quick wins.
- **Data protection:** a data protection impact assessment and consent before any real email is used.
- **Ownership:** the team lead owns targets and the automation level; IT owns access; users own every reply.
- **Go or no-go rule:** roll out only if the pilot meets the High-priority recall and automation targets on real email.

---

## 10. Proof of concept

### What the app does (seven pages)

| Page | What it shows |
|---|---|
| **Transformation** | The business case in seven tabs: landscape, stakeholders, AS-IS map and pain points, alternatives, TO-BE map and framework, technology, value and roadmap |
| **Model Demo** | Pick an example (or write your own) and see category, priority, action, deadline, confidence and the reasons; a reply draft (template or AI). *Model check*: measured accuracy against baselines, confusion matrix, typo stress test |
| **Inbox** | All analysed emails with filters, details, a suggested reply draft and *Mark done*; CSV download |
| **Review Queue** | Emails the model was unsure about; confirm or correct (every decision logged). *Learn from the reviews*: retrain, see before and after accuracy, then a person decides whether to use it |
| **Timeline** | Reply-by deadlines as Overdue, Due today, Upcoming and Done |
| **KPIs & Insights** | Targets next to measured results, the automation slider, workload insights, the time-saved estimate |
| **Gmail & Calendar** | Laptop only, Gmail **test** account: read, analyse, preview and apply labels, preview and create reminders |

### How the model decides

- **Category (hybrid).** Clear-cut rules run first (calendar invitation, ticket or case number, unsubscribe
  footer or marketing sender, invoice or payslip). A machine-learning model (TF-IDF word and character features,
  then logistic regression) gives probabilities for all six categories. If the rule and the model disagree, or
  confidence is below 0.40, the email goes to the Review Queue.
- **Action.** Ordered rules (auto-reply, receipt, newsletter, short thank-you, meeting, follow-up, request or
  question, information), with the model as a fallback.
- **Priority.** A transparent points system: for example needs a response +30, urgent wording +30, deadline soon
  +30, escalation +35, overdue +35, VIP sender +30 (only if a reply is needed), promotion minus 100. 60 or more
  is High; 30 or more is Medium.
- **Deadline.** Explicit deadlines in the text are detected ("by end of day", "within 24 hours", "by Friday",
  "before 3pm today"); otherwise a default by priority applies (High 4 hours, Medium 24 hours, Low 72 hours,
  which are design assumptions).
- **Learning loop.** Reviewed emails become labelled examples; the model can be retrained and is measured on
  emails it did not learn from before a person decides to use it. (Simulation: reviewing the 38 queued emails
  raised challenge-set category accuracy from 85.7% to 90.5%.)

### How we measured it

- **No leakage:** the 600 emails are split by template, so the 175 test emails use wording the model never saw
  in training (425 training emails).
- **A separate challenge set** of 42 hand-written emails, scored once after the settings were frozen.
- **Baselines:** majority class, rules only and ML only, so the hybrid has to earn its place.
- **Cross-validation** (grouped 5-fold) on the training emails to choose the settings.
- **Typo stress test:** up to 20% of words with typos.

### Results (hybrid model, measured on synthetic data)

| | Test set (175 emails) | Challenge set (42 emails) |
|---|---|---|
| Category accuracy | 81.1% (rules only 66.9%, ML only 81.1%) | 85.7% (rules only 50.0%, ML only 81.0%) |
| Action accuracy | 97.1% (rules only 96.6%, ML only 65.7%) | 78.6% (rules only 78.6%, ML only 54.8%) |
| Priority accuracy | 93.1% (rules only 90.3%, ML only 86.9%) | 88.1% (rules only 85.7%, ML only 81.0%) |
| High-priority recall | 100% (26 of 26) | 100% (8 of 8) |
| Sent to Review Queue | 18.3% | 28.6% |

The hybrid equals or beats both rules only and ML only on every task in both sets. With typos in 20% of words,
test-set priority accuracy goes from 93.1% to 91.4% and High-priority recall from 100% to 96.2%, and more emails
go to review, which is the safe reaction.

> These figures are probably optimistic: the same author wrote the templates, the rules and the challenge set.
> They show the model working as designed, not how well it would do on a real inbox.

### Integration and quality

- **Gmail and Google Calendar** work on a separate test account, run on the laptop only. Live-checklist steps 1
  to 6, 9 to 13, 15 and 17 passed (as reported by the project owner); steps 7, 8, 14, 16 and 18 to 20 are not run
  yet.
- **187 automated tests** cover the data, rules, scoring, deadlines, model, database, every page, the KPIs, the
  business case, the theme, AI drafts (against a fake AI service) and the Gmail and Calendar logic (against fake
  Google services), including "a preview never writes anything" and "the wrong account is refused".
- **Online demo** on Streamlit Community Cloud with synthetic data only: <https://smartinbox-2skhomhup5wsa7njdlftjz.streamlit.app/>

---

## 11. User experience and design

The interface was redesigned to look professional and be easy to read in a presentation:

- **Light theme:** white pages, a soft grey menu, deep forest green for actions and highlights, a crimson accent
  line under each page title.
- **Larger text everywhere:** 17 px base size, Source Serif 4 for headlines and Inter for text, on one consistent
  type scale.
- **Aligned layout:** one 1240 px content width on every page; cards, tables and charts line up.
- **Page headers** show the step number ("01 / 07"), a line icon, the title and a one-line purpose.
- **Business first:** the app opens on the Transformation page, so a reader sees the thinking before the build.
- **Process maps** are drawn as sharp swimlane diagrams with pain point badges (AS-IS) and "fixes P1 to P6"
  badges (TO-BE).
- **Accessible charts:** colours checked for contrast on white and for colour-blind readability; status is shown
  with symbols and words, never colour alone.

---

## 12. Video walkthrough

A 3-minute screen recording of the app with a voice-over, from the AS-IS process to the TO-BE process and the
working prototype: [docs/video/smartinbox_as_is_to_be.mp4](video/smartinbox_as_is_to_be.mp4) (1080p, English
captions included; captions also as [SRT](video/smartinbox_as_is_to_be.srt)).

| Time | Section | Narration |
|---|---|---|
| 0:00 | Opening | SmartInbox: from inbox overload to a managed workflow. In three minutes: how email is handled today, what goes wrong, and the process we redesigned, built and tested. |
| 0:11 | Context | Our setting is Meridian Advisory, a fictional but representative consulting firm. Its client services managers coordinate clients, experts and finance almost entirely by email. We mapped six stakeholder groups by influence and interest, and their pain points are hypotheses we will test in interviews. |
| 0:31 | AS-IS process | This is the AS-IS process. Every email lands in one long list, sorted by time, not by importance. The inbox owner rescans the same subjects, decides urgency in their head, and keeps deadlines in memory. Replies go out when remembered, often late, and each one is written from scratch. The client chases, and the team lead only hears about delays when someone escalates. |
| 0:55 | Diagnosis | That gives six pain points, P1 to P6. For each one, we recorded the effect on the business, the root cause, and the metric that will track it. The root cause is not a lack of software. Priorities and deadlines live in people's heads, not in a shared process. |
| 1:12 | Alternatives | So automation was only one option. We scored seven alternatives, including no change, a team email charter, a triage rota, a helpdesk tool, and a language model deciding everything. Process redesign plus a hybrid SmartInbox scored highest, and it still wins with equal weights. |
| 1:30 | TO-BE process | Here is the TO-BE process. SmartInbox reads each email and proposes a category, a priority, an action and a reply-by deadline, with its reasons. A confidence check decides what happens next. Confident emails are labelled and scheduled automatically. Unsure ones go to a Review Queue, where a person decides. The team lead sets the automation level and reviews the figures weekly. Each green badge shows which pain point a step removes. |
| 1:59 | Prototype | The working prototype makes this real. On an email it never trained on, it finds a high priority reply, due before 3 pm today, and explains every point. Gen-AI only drafts a reply when someone asks, and nothing is ever sent automatically. Unsure emails wait in the Review Queue for a person. The Timeline shows what is overdue, due today and upcoming. The automation slider shows the trade-off between speed and unchecked mistakes. |
| 2:27 | Value | On synthetic emails it never saw in training, the model caught every high priority email and handled more than seventy percent automatically. Action accuracy on the hardest emails is still below target, and we report that openly. These are synthetic results, so the next step is a four week pilot with five volunteers, to measure time saved, satisfaction and real accuracy. |
| 2:51 | Close | SmartInbox does not replace judgement. It removes the sorting and remembering, so people can focus on the replies that matter. Thank you. |

The narration is a synthetic voice (Kokoro text to speech), which the closing card states. To record it in your
own voice, follow [docs/video_script.md](video_script.md), which also says what is on screen in each section.

---

## 13. Limitations and open gaps

- **Synthetic data only.** Accuracy on a real inbox is unknown until a consented pilot.
- **Stakeholder pain points are hypotheses** until the interviews are done.
- **Time saved and user satisfaction are not measured**; the time-saved figure is an estimate.
- **Action accuracy on informal, hand-written emails** (78.6%) is below its 85% target.
- **English only**; the deadline detector uses patterns and misses unusual wording or time zones.
- **A retrained model is used only until the app restarts** (it is not saved to disk).
- **Gmail and Calendar** are not fully live-tested (steps 7, 8, 14, 16 and 18 to 20 of the checklist).
- **Google Testing-mode sign-ins expire after about 7 days**; reconnecting takes one double-click.
- **The Windows scripts** could only be test-run on Linux by the developer.

---

## 14. Next steps

| # | Step | Who | Closes |
|---|---|---|---|
| 1 | Run five 20-minute interviews with the kit in `docs/stakeholder_engagement.md`; record what people said | Student | Criterion 2 |
| 2 | Update the pain points and the stakeholder note in `smartinbox/business_case.py` with what was confirmed, contradicted or new | Student | Criterion 2 |
| 3 | Run the remaining live checklist steps (7, 8, 14, 16, 18 to 20) on the Gmail test account | Student | Criterion 10 |
| 4 | Pilot: 5 volunteers with consent, one week without and one week with SmartInbox; measure time saved, satisfaction and real accuracy | Team | Criterion 9 |
| 5 | Go or no-go: roll out only if the pilot meets the High-priority recall and automation targets on real email | Team lead | Criterion 9 |
| 6 | Optional: re-record the video in your own voice | Student | Presentation |

---

## 15. Viva preparation

**Why not just use ChatGPT for everything?**
Decisions need to be explainable, repeatable and measurable. A language model gives different answers between
runs, costs money per email and is hard to audit. Gen-AI is used where it is strong and low risk (drafting text),
with a person in charge.

**How do you know it works?**
A held-out synthetic test set with templates the model never saw, a hand-written challenge set scored once,
baselines, cross-validation and a typo stress test. On real email it is unproven until a pilot, and we say so.

**What happens when the model is wrong?**
Unsure emails go to a person. Labels are reversible. Nothing is ever sent, deleted or archived. The costly
mistake (missing an urgent email) is tracked with its own KPI, High-priority recall, which was 100% on both sets.

**What did you choose not to automate, and why?**
Sending replies (trust and accountability), setting targets and the automation level (a business decision), and
team email norms (a process fix, not a technology one).

**Why is this transformation and not just a tool?**
The redesign comes first: a triage step, one shared priority rule, a record of reply deadlines, a human review
step and a weekly KPI review by the team lead. The tool makes that process cheap to run.

**What would you do with another month?**
The five stakeholder interviews, then a four-week pilot with five volunteers, measuring time saved, satisfaction
and real accuracy against the targets.

**Where did AI help you build it, and what did you decide yourself?**
An AI coding assistant wrote most of the code to my specification. I framed the problem, set the constraints,
chose between the options and accepted results only when a test or measurement backed them. The decision record
lists each decision, the options and the reason.

---

## Appendix A. Running the project

**On Windows 11** (details in the README):
1. Install Python 3.13 from python.org and tick "Add python.exe to PATH".
2. Download the project ZIP from GitHub and extract it.
3. Double-click `setup_windows.bat` (once), then `run_app.bat`. The app opens at <http://localhost:8501>.
4. Optional: `run_tests.bat` should end with "187 passed".

**Online:** <https://smartinbox-2skhomhup5wsa7njdlftjz.streamlit.app/> (synthetic data only; Gmail and Calendar are available on the laptop only).

**Optional AI drafts:** add an OpenRouter key to `.env` on the laptop, or to the Streamlit Cloud secrets for the
online demo. Without a key the app uses template drafts.

**Optional Gmail and Calendar:** follow `docs/GOOGLE_SETUP.md` with a separate test account, then
`connect_gmail.bat`.

## Appendix B. Glossary

| Term | Meaning |
|---|---|
| AS-IS / TO-BE | The process as it works today / as it will work after the change |
| Swimlane map | A process diagram with one column per role, showing who does each step |
| Pain point (P1 to P6) | A problem in the AS-IS process, with its effect, root cause and a KPI |
| KPI | Key performance indicator: a number that shows whether the change works |
| Hybrid model | Transparent rules plus a machine-learning model, combined |
| TF-IDF and logistic regression | A classic, explainable text classifier that learns which words point to which label |
| Confidence threshold | How sure the model must be before it acts without a person (0.40 in the app) |
| Review Queue | The list of emails the model was unsure about, for a person to confirm or correct |
| High-priority recall | Of all truly urgent emails, the share the model marked High |
| Automation rate | The share of emails handled without a person checking |
| Synthetic data | Realistic but made-up emails, used so no real person's email is exposed |
| Challenge set | Hand-written emails, harder than the generated ones, scored once at the end |
| Gen-AI | Generative AI: a language model that writes text (here: reply drafts only, on click) |
