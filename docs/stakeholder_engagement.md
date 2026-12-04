# SmartInbox: stakeholder engagement kit

The pain points on the Transformation page are **hypotheses**. This kit is how to test them with real people.
Do not change a hypothesis to "confirmed" unless someone actually said it.

## Who to talk to (five conversations of about 20 minutes)

| # | Stakeholder | Why | Status |
|---|---|---|---|
| 1 | An inbox owner who handles client requests | Primary user | Not yet done |
| 2 | A second inbox owner (different team or seniority) | Check the pain is shared | Not yet done |
| 3 | A team lead or manager | Sponsor; sets targets and the automation level | Not yet done |
| 4 | Someone from finance or operations | Invoice and payment emails | Not yet done |
| 5 | Someone from IT or data protection | Access, privacy, approval | Not yet done |

Classmates, family members or contacts in similar roles are fine for a course project. Say clearly that the
interview is for a university project, ask permission to take notes, and do not record names in the report.

## Interview guide

**Opening (2 minutes):** what we are exploring (how people handle a busy work inbox), that there are no right
answers, and that notes will be anonymous.

**Inbox owners**
1. Walk me through the first 15 minutes of your working day with email.
2. Roughly how many emails a day? How many actually need something from you?
3. How do you decide what to answer first? Has that ever gone wrong? What happened?
4. How do you remember to reply or follow up? Have you missed a deadline because of email?
5. Which emails are the biggest waste of time?
6. If a tool sorted and prioritised your email, what would make you trust it? What would make you switch it off?
7. Would you let a tool draft replies? Send them? Why or why not?

**Team leads**
1. How do you know whether client emails are answered on time today?
2. What happens when a reply is late? How often?
3. Which numbers would you want to see every week?
4. How much automation would you accept, and who should decide when the tool is unsure?

**Finance / operations**
1. Which emails about invoices or payments matter most? What happens if they wait?
2. Which words or senders always mean "urgent" for you?

**IT / data protection**
1. What would you need to approve a tool that reads work email?
2. Which permissions, data locations or AI uses would be a red line?

**Closing:** "Is there anything I should have asked?"

## Short survey (optional, five questions)

1. Emails received on a typical day: under 25 / 25 to 50 / 50 to 100 / over 100.
2. Minutes a day spent sorting and re-reading email (not replying): your best estimate.
3. In the last month, did you miss or answer late an email that mattered? Never / once / several times.
4. I would trust a tool to label and prioritise my email if I could see why: 1 (disagree) to 5 (agree).
5. I would want a tool to send replies for me: 1 (disagree) to 5 (agree).

## Shadowing sheet (one morning of triage)

| Time | What the person did | Minutes | Pain point (P1 to P6) or new |
|---|---|---|---|
| | | | |

## Findings (fill in after the interviews)

| # | Who (role only) | What they said (short quote or summary) | Confirms | Contradicts | New insight |
|---|---|---|---|---|---|
| 1 | | | | | |
| 2 | | | | | |
| 3 | | | | | |
| 4 | | | | | |
| 5 | | | | | |

## After the interviews

1. Update `STAKEHOLDERS` and `PAIN_POINTS` in `smartinbox/business_case.py`: keep what was confirmed, change what
   was contradicted, add what was new.
2. Change the note on the Stakeholders tab (`STAKEHOLDER_NOTE`) from "working hypotheses" to "validated in N
   interviews", and say what changed.
3. If a finding changes a design decision, add it to `docs/decision_record.md`.
