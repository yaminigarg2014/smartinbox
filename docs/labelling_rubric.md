# Labelling rubric – what the "correct" answer means

The synthetic emails and the 42 challenge emails were labelled with these rules.
The model's accuracy is measured against these labels, so they define what
"correct" means in this project. Different people could reasonably label some
emails differently. That ambiguity is part of why no model reaches 100%.

## Categories (the main purpose of the email)

| Category | Meaning | Examples |
|---|---|---|
| Work | Internal or client work, projects, approvals, HR/IT notices | draft review, staffing, status update, policy update |
| Finance | Money documents and processes | invoices, payment reminders, payslips, expense claims, bank alerts |
| Meetings | Arranging, changing or responding to meetings | invitations, reschedules, agendas, accepted/declined |
| Personal | Family and friends | dinner plans, photos, family news |
| Promotions | Marketing and newsletters | sales, offers, digests, webinars |
| Customer Support | Customers' problems and support-ticket traffic | login problems, complaints, ticket updates |

When an email fits two categories, its **main purpose** decides: a call to discuss
an invoice is **Meetings**, and a customer charged twice is **Customer Support**.

## Actions (what the email needs from you)

| Action | Meaning |
|---|---|
| Reply required | Asks a question or makes a request that you answer |
| Follow-up required | Chases something already pending (reminders, overdue items, "any update?") |
| Meeting/scheduling action | Asks you to accept, arrange, pick or move a meeting time |
| Information only | Worth reading, but no response is needed (notices, statements, updates) |
| No action | Can be ignored (marketing, receipts, auto-replies, short thank-yous) |

## Priority (true label)

Applied in this order. The first rule that matches wins:

1. **Promotions** are always **Low**, even if they say "urgent" or "today only".
2. **Escalations, overdue/final notices and personal emergencies** are **High**.
3. **Personal** emails are **Medium** if urgent or due today/tomorrow, otherwise **Low**.
4. Emails needing a response, plus a deadline today/tomorrow, urgent wording or a VIP sender, are **High**.
5. Casual social requests (coffee, lunch) are **Low**.
6. Any other email needing a response is **Medium**.
7. Security alerts and urgent notices that need no reply are **Medium**.
8. Everything else is **Low**.

The model does **not** see these rules. It estimates priority with a points system
(see `smartinbox/priority.py` and `PRIORITY_WEIGHTS` in `smartinbox/config.py`).

## Reply-by deadline

Only for Reply / Follow-up / Meeting actions:

- If the email names a deadline ("by end of day", "within 24 hours", "by Friday",
  "by 12 December", "tomorrow morning", "before 3pm today"), that deadline is used.
- Otherwise the default for its priority applies: **High 4 h, Medium 24 h, Low 72 h**.
  These default times are design assumptions. They are not measured facts.
