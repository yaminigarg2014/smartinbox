# <img src="assets/smartinbox_icon.png" width="36" alt=""> SmartInbox

**AI-assisted email classification, prioritisation and reply-deadline scheduling.**
MBA Business Digital Transformation project.

SmartInbox reads an inbox and decides, for every email:

| Question | Possible answers |
|---|---|
| **Category:** what is it about? | Work · Finance · Meetings · Personal · Promotions · Customer Support |
| **Priority:** how important is it? | High · Medium · Low |
| **Action:** what does it need from me? | Reply required · Follow-up required · Meeting/scheduling action · Information only · No action |
| **Deadline:** reply by when? | A date and time, from the email's own wording or a default by priority |

Every decision comes with a **reason** and a **confidence score**. Uncertain emails go
to a **Review Queue** for a person to confirm. A **KPIs & Insights** page compares proposed
targets with measured results, and an optional **AI reply draft** can be written for any email
that needs an answer (you check it; nothing is ever sent). On your own laptop it can also put
`SmartInbox/…` **labels in a Gmail test account** and add reply-by reminders to
**Google Calendar**, always after a preview and your typed confirmation.

> **No real email is needed.** The app ships with 600 fictional (synthetic) emails.
> Gmail is optional and only ever used with a **separate test account**.

The app opens on the **Transformation** page: the business thinking behind the build (landscape,
stakeholders, AS-IS process map and pain points, alternatives beyond automation, TO-BE blueprint,
technology choices, value and roadmap). How each point of the project brief is covered, and what
is still open, is in [docs/brief_compliance.md](docs/brief_compliance.md).

**Full project report:** [docs/PROJECT_REPORT.md](docs/PROJECT_REPORT.md) covers the whole project,
section by section against the brief's ten points, with every figure labelled as a target, a
measurement or an estimate.

**3-minute video walkthrough** (AS-IS to TO-BE, with voice-over):
[docs/video/smartinbox_as_is_to_be.mp4](docs/video/smartinbox_as_is_to_be.mp4)
(captions in [docs/video/smartinbox_as_is_to_be.srt](docs/video/smartinbox_as_is_to_be.srt),
script in [docs/video_script.md](docs/video_script.md)).

![Transformation page](docs/screenshots/transformation.png)

---

## Contents
1. [Run it on Windows 11 (step by step)](#1-run-it-on-windows-11-step-by-step)
2. [What you can do in the app](#2-what-you-can-do-in-the-app)
3. [Optional: connect a Gmail test account and Google Calendar](#3-optional-connect-a-gmail-test-account-and-google-calendar)
4. [Put the free online demo on Streamlit Community Cloud](#4-put-the-free-online-demo-on-streamlit-community-cloud)
5. [Configuration](#5-configuration)
6. [Running the tests](#6-running-the-tests)
7. [Troubleshooting](#7-troubleshooting)
8. [How it works](#8-how-it-works)
9. [Model results (synthetic data)](#9-model-results-synthetic-data)
10. [Safety and privacy](#10-safety-and-privacy)
11. [Limitations](#11-limitations)
12. [Project structure](#12-project-structure)
13. [Mac / Linux commands](#13-mac--linux-commands)

---

## 1. Run it on Windows 11 (step by step)

You do this once. It takes about 10 to 15 minutes, most of it waiting for downloads.

### Step 1: Install Python (skip if you already have Python 3.12, 3.13, 3.14 or 3.15)
1. Go to <https://www.python.org/downloads/windows/>, find the newest **Python 3.13.x** release
   and click **Windows installer (64-bit)**. (3.13 and 3.12 are the versions SmartInbox was
   tested on most; 3.14 and 3.15 also install.)
2. Run the installer. **On the first screen, tick "Add python.exe to PATH"**, then click **Install Now**.
3. When it finishes, click **Close**.

Already have several Pythons? That's fine. `setup_windows.bat` picks 3.13 or 3.12 if
they are installed, otherwise the newest one.

### Step 2: Download SmartInbox
1. On this project's GitHub page click the green **Code** button, then **Download ZIP**.
2. Open your **Downloads** folder, right-click the ZIP, then **Extract All…**, then **Extract**.
3. Move the extracted folder somewhere simple, for example `Documents\smartinbox`.
   Avoid OneDrive-synced folders if you can, because syncing can lock files during setup.

(If you know Git, `git clone` works too.)

### Step 3: Set it up
1. Open the SmartInbox folder. You should see `app.py`, `setup_windows.bat`, `run_app.bat` …
2. **Double-click `setup_windows.bat`.**
   - If Windows shows *"Windows protected your PC"*, click **More info**, then **Run anyway**.
     This warning appears for any downloaded script. You can open the `.bat` file in Notepad to see
     that it only creates a `.venv` folder and installs the packages in `requirements.txt`.
3. Wait until the black window says **SUCCESS - setup is complete** (2 to 5 minutes), then press any key.

### Step 4: Start the app
1. **Double-click `run_app.bat`.** A black window opens. **Keep it open**, because it *is* the app.
2. Your browser opens <http://localhost:8501> after a few seconds. If it doesn't, type that address yourself.
3. The very first start takes up to about 30 seconds while the model trains.
4. **To stop the app:** close the black window (or press `Ctrl + C` in it).

Each time you want to use SmartInbox again, just double-click `run_app.bat`.

---

## 2. What you can do in the app

Use the menu on the left.

| Page | What it shows |
|---|---|
| **Transformation** | The business case in seven tabs: *Landscape* (the firm, its email processes, dependencies, challenges), *Stakeholders* (influence and interest map, needs, engagement plan), *AS-IS* (swimlane process map with pain points P1 to P6, root causes and the KPI that tracks each), *Alternatives* (seven options, including no change and pure process redesign, scored on weighted criteria), *TO-BE* (swimlane map showing which step removes which pain point, solution framework, integration scope), *Technology* (selection matrix and principles), *Value & roadmap* (benefits, costs, risks, phased plan). |
| **Model Demo** | *Try an email*: pick an example (or write your own) and see the category, priority, action, deadline, confidence and the reasons behind each, plus a reply draft (template, or AI). *Model check*: measured accuracy on held-out synthetic emails, compared with simpler baselines, the confusion matrix, and a **typo stress test** (accuracy when 5 to 20% of words have typos). |
| **Inbox** | All analysed emails with filters (category, priority, action, deadline, needs review). Select a row for details, a **suggested reply draft** (template, or **Draft with AI**), and *Mark done*. Download as CSV. |
| **Review Queue** | Emails where the model was unsure. Confirm or correct them. Every decision is logged. *Learn from the reviews*: retrain the model with the reviewed emails, see **before/after accuracy** measured on emails it did not learn from, then decide whether to use it. A clearly labelled simulation shows what reviewing the whole queue would achieve. |
| **Timeline** | Reply-by deadlines: Overdue · Due today · Upcoming · Done, as a chart and a tick-off list. |
| **KPIs & Insights** | *Business KPIs*: each KPI with its **proposed target**, the **measured** result on the test and challenge sets, and a status; estimates and unmeasured KPIs are labelled as such. *Automation vs human review*: a slider shows, with measured numbers, how many emails SmartInbox handles alone and how many mistakes go unchecked at each confidence level. *Inbox insights*: workload charts. *Time saved*: an estimate you can adjust with sliders (clearly marked as an estimate, not a measurement). |
| **Gmail & Calendar** | Only on your own laptop, with a Gmail **test** account: read, analyse, label and schedule. See section 3. |

The synthetic inbox uses a **simulated "now"** (4 December 2026, 10:00) so the deadlines
always look the same. You can change it in the sidebar.

| AS-IS process map | TO-BE process map |
|---|---|
| ![AS-IS process map](docs/screenshots/as_is_map.png) | ![TO-BE process map](docs/screenshots/to_be_map.png) |
| **Alternatives** | **Model Demo** |
| ![Alternatives](docs/screenshots/alternatives.png) | ![Model Demo](docs/screenshots/model_demo.png) |
| **Inbox** | **Timeline** |
| ![Inbox](docs/screenshots/inbox.png) | ![Timeline](docs/screenshots/timeline.png) |
| **Review Queue** | **Model check** |
| ![Review Queue](docs/screenshots/review_queue.png) | ![Model check](docs/screenshots/model_check.png) |
| **KPIs & Insights** | **Inbox insights** |
| ![KPIs](docs/screenshots/kpis.png) | ![Inbox insights](docs/screenshots/insights.png) |
| **Automation vs human review** | **Learn from the reviews** |
| ![Automation vs human review](docs/screenshots/automation.png) | ![Learn from the reviews](docs/screenshots/learning.png) |
| **AI reply draft** | |
| ![AI reply draft](docs/screenshots/ai_draft.png) | |

**Look and feel.** A professional light theme: white pages, a soft grey menu, deep forest green
`#145C47` for actions and highlights, Source Serif 4 headlines and Inter text. The base text size
is 17 px, with one consistent type scale and a 1240 px content width so pages line up. Colours and
fonts are in `.streamlit/config.toml`; the extra styling is in `smartinbox/theme.py`. Chart colours
were checked for contrast on white and for colour-blind readability. Page icons are SmartInbox's
own line icons (drawn in `smartinbox/theme.py`), not emojis.

---

## 3. Optional: connect a Gmail test account and Google Calendar

This lets SmartInbox work on a **real Gmail inbox**, but only a **new, separate test account**
that you create for this. Never use your personal account. The app refuses any address
other than the one you configure.

**Follow the click-by-click guide: [docs/GOOGLE_SETUP.md](docs/GOOGLE_SETUP.md)** (about 45 minutes, once).
In short:

1. Create a new Gmail account just for testing.
2. In Google Cloud (free): create a project, enable the **Gmail API** and **Google Calendar API**,
   set up the consent screen in **Testing** mode, add the test account as a **test user**,
   create a **Desktop app** OAuth client and save it as **`credentials.json`** in the SmartInbox folder.
3. Open `.env` in Notepad and set `SMARTINBOX_TEST_ACCOUNT=` to the test address.
4. Double-click **`connect_gmail.bat`** and sign in with the test account. This creates `token.json`.
5. Optional: double-click **`load_test_emails.bat`** to copy 40 fictional emails into the test inbox.
6. Start the app and open **Gmail & Calendar**:
   1. **Fetch & analyse.** This step is read-only.
   2. **Preview labels**, type the test address, then click **Apply labels in Gmail**.
   3. **Preview calendar reminders**, type the test address, then click **Add to Google Calendar**.

Then fill in **[docs/LIVE_TEST_CHECKLIST.md](docs/LIVE_TEST_CHECKLIST.md)** with what you saw.

![Gmail & Calendar page](docs/screenshots/gmail_calendar.png)

**Labels it creates in Gmail** (under a `SmartInbox` parent label):
`SmartInbox/Category/<Work…>`, `SmartInbox/Priority/<High|Medium|Low>`,
`SmartInbox/Action/<…>`, `SmartInbox/Due/<Overdue|Today|Upcoming>`, `SmartInbox/Needs-review`.
Running it again updates labels rather than duplicating them. Your own labels are never touched.

**Calendar reminders** are named `[SmartInbox] Reply: <subject>`. They are 30 minutes long, have a
pop-up reminder, have **no guests**, and send no invitations. Running it again updates the same events.

> **Status:** the Gmail and Calendar code is tested automatically against fake Google services
> and Google's official API definitions. It has also been **run on a real test account** (4 Dec 2026,
> as reported by the project owner): live-checklist steps 1 to 6, 9 to 13, 15 and 17 passed (connect,
> import test emails, fetch & analyse, label preview, apply labels, add calendar reminders).
> Steps 7, 8, 14, 16 and 18 to 20 (wrong-account refusal, no duplicates on re-run, Done after a reply,
> token deletion) have not been run live yet; they are covered by the automated tests only.

---

## 4. Put the free online demo on Streamlit Community Cloud

The online demo uses **synthetic emails only**. Gmail and Calendar are switched off there.

1. Make sure the code is on GitHub in a **public** repository.
2. Go to <https://share.streamlit.io/> and click **Continue with GitHub**. Approve access when GitHub asks.
3. Click **Create app**, then **Deploy a public app from GitHub** (wording may vary).
4. Fill in:
   - **Repository:** `your-github-name/smartinbox`
   - **Branch:** `main`
   - **Main file path:** `app.py`
   - **App URL:** choose a name, e.g. `smartinbox-demo`
5. Open **Advanced settings**:
   - **Python version:** `3.12`
   - **Secrets:** paste this line, then click **Save**:
     ```toml
     SMARTINBOX_DEMO_MODE = "true"
     ```
   - *Optional, AI drafts online:* add a second line `OPENROUTER_API_KEY = "your key"`. The key stays in
     Streamlit's private Secrets box, never in the code. **But** anyone who opens the public demo can
     then use up your free OpenRouter quota, so only do this for the presentation and remove it afterwards
     (**Manage app → ⋮ → Settings → Secrets**).
6. Click **Deploy**. The first build takes about 3 to 5 minutes. Afterwards the app has a public link
   you can share, for example `https://smartinbox-demo.streamlit.app`.

Good to know: free apps "go to sleep" after some days without visitors. Click **Yes, get this
app back up** to wake it. Corrections made in the online demo are not kept after it restarts,
which is fine for a demo.

---

## 5. Configuration

Personal settings live in **`.env`** (created by `setup_windows.bat` from `.env.example`). Open it with Notepad:

| Setting | Meaning |
|---|---|
| `SMARTINBOX_TEST_ACCOUNT` | Your **test** Gmail address. Required for Gmail and Calendar. SmartInbox refuses any other account. |
| `SMARTINBOX_YOUR_NAME` | Name used to sign suggested replies (default `Alex`). |
| `SMARTINBOX_VIP_SENDERS` | Extra VIP senders, comma separated. Their requests get more priority points. |
| `OPENROUTER_API_KEY` | Optional. Turns on **Draft with AI** (see below). Leave empty to use template drafts only. |
| `SMARTINBOX_AI_MODEL` | Optional. The OpenRouter model to use (default `google/gemma-4-26b-a4b-it:free`, a free model). |

Restart the app after changing `.env`.

### AI reply drafts

Without a key, every reply suggestion is a filled-in **template** (free, offline, always works).
With a key, a **Draft with AI** button appears under the template:

1. Create a free account at <https://openrouter.ai>, open **Keys**, create a key.
2. Open `.env` in Notepad and paste it after `OPENROUTER_API_KEY=` (no spaces, no quotes). Save.
3. Restart the app. The button appears on the Model Demo and Inbox pages.

How it behaves:
- Only the email you click on is sent to OpenRouter, and only when you click the button.
  The model is told to treat the email as data, not instructions (so an email saying "ignore
  your instructions" cannot take over the reply), not to invent facts, and to stay under 160 words.
- Emails that need no reply (*Information only*, *No action*) never call the AI.
- If the free model is busy (free models are shared and rate-limited, about 50 requests a day on
  a free account), SmartInbox retries, tries a free backup model, and otherwise shows the template
  with the reason. The AI never sends anything; you copy, check and edit the draft yourself.
- **Never put the key on GitHub or in Streamlit Cloud secrets** of a public demo: anyone using the
  demo would spend your quota. `.env` is in `.gitignore`.

Model and scheduling settings (priority points, High/Medium thresholds, default reply times
High 4 h · Medium 24 h · Low 72 h, label names, calendar settings) are in
**`smartinbox/config.py`**, with a comment on each. The default reply times are design
assumptions, not measured facts.

---

## 6. Running the tests

Double-click **`run_tests.bat`**. The last line should say **`187 passed`**.

The tests cover the data generator, rules, priority scoring, deadline detection, the model,
the database, every app page (run headlessly), the KPI calculations, the theme, the AI reply
drafts (against a **fake** OpenRouter server, so no key or internet is needed), the automation
trade-off, retraining from reviews, the typo stress test, and the Gmail and
Calendar logic using **fake** Google services. In particular, they check that a preview never writes anything, that the
wrong account is refused, and that labels and events are not duplicated.

To regenerate the data or the model results:
```bash
.venv\Scripts\python.exe -m smartinbox.data_generator
.venv\Scripts\python.exe -m smartinbox.evaluate
```
The second command rewrites `docs/model_results.md`.

---

## 7. Troubleshooting

| Problem | What to do |
|---|---|
| `setup_windows.bat` says **Python was not found** | Install Python (section 1, step 1) and **tick "Add python.exe to PATH"**. Then close the window and run the setup again. If it still fails, restart Windows. |
| Typing `python` opens the **Microsoft Store** | Install Python from python.org as above. Optionally turn off *Settings → Apps → Advanced app settings → App execution aliases → python.exe*. |
| **"Windows protected your PC"** | Click **More info**, then **Run anyway**. |
| Setup fails while **installing packages** | Check your internet connection and run `setup_windows.bat` again (it is safe to re-run). On a work or university network a firewall may block downloads; try a home network. |
| Setup shows **"No matching distribution"**, **"metadata-generation-failed"** or **"Could not find … vswhere.exe"** | Your Python version has no ready-made packages. Install **Python 3.13 "Windows installer (64-bit)"** (section 1, step 1), **delete the `.venv` folder** in the SmartInbox folder, and run `setup_windows.bat` again. |
| Setup says **"not the 64-bit Intel/AMD version"** | Common on ARM (Snapdragon) laptops. Install Python 3.13 **"Windows installer (64-bit)"** (it runs on ARM too), delete the `.venv` folder and run the setup again. |
| Setup error mentions **long paths** or a very long file name | Move the folder to a short path such as `C:\smartinbox` and run the setup again. |
| `run_app.bat` says **"Setup has not been run yet"** | The `.venv` folder is missing. Run `setup_windows.bat`. |
| Browser shows **"This site can't be reached"** | Wait 30 seconds and refresh. The app takes a while to start. Check that the black window is still open. |
| **Port 8501 is already in use** | An old copy is still running. Close all SmartInbox black windows, or restart Windows, then run `run_app.bat` again. |
| Windows Firewall asks about **Python** | Click **Allow** (private networks), or **Cancel**. The app only needs your own computer. |
| App looks stuck or shows an old result | Press **R** in the browser page or click ⋮ → **Rerun**. To reset the synthetic inbox, delete `data\smartinbox.db` and restart the app. |
| **Gmail & Calendar** page shows red steps | Follow the checklist on that page and `docs/GOOGLE_SETUP.md`. |
| `connect_gmail.bat`: **credentials.json not found** | Make sure the file is in the SmartInbox folder and is not named `credentials.json.json` (turn on *View → Show → File name extensions*). |
| Google says **"Access blocked … has not completed the Google verification process"** | Your test account is not listed as a test user. Add it under **Test users** (GOOGLE_SETUP step 4). |
| Google says **"Google hasn't verified this app"** | Normal for Testing mode. Click **Advanced**, then **Go to SmartInbox (unsafe)**. |
| `connect_gmail.bat` says **STOPPED** | You signed in with a different account. Run it again and choose the test account. |
| App says **"sign-in has expired"** or **invalid_grant** | Google ends Testing-mode sign-ins after about 7 days. Run `connect_gmail.bat` again and restart the app. |
| App says **permissions are missing** | During sign-in you didn't tick both boxes. Delete `token.json` and run `connect_gmail.bat` again, ticking Gmail **and** Calendar. |
| Error **403 … API has not been used / is disabled** | Enable the Gmail API and Google Calendar API in your Google Cloud project (GOOGLE_SETUP step 3), wait a minute, try again. |
| Gmail fetch finds **0 emails** | The test inbox is empty or the search filter is too narrow. Run `load_test_emails.bat`, or change the search to `in:inbox`. |
| Online demo shows **`AttributeError: 'NoneType' object has no attribute '__dict__'`** | Fixed in the current code (it happened when the online app updated itself). Make sure the app runs the latest version: **Manage app → ⋮ → Reboot app**. |
| Online demo shows **"Your app is in the oven"** for a long time | The first build can take 5 minutes. If it fails, open **Manage app → Logs**; check the Python version is 3.12. |

Still stuck? Copy the exact error text from the black window and search for it, or ask your tutor.

---

## 8. How it works

```
 Synthetic CSV ──┐                                         ┌─▶ Streamlit pages
                 ├─ email source ─▶ analysis pipeline ─▶ SQLite ─┤   Model Demo · Inbox · Review · Timeline
 Gmail test acct ┘                  category · action          │   Gmail & Calendar (local only)
                                    priority · deadline        ├─▶ Gmail labels   (preview → confirm)
                                                               └─▶ Calendar events (preview → confirm)
```

- **Category (hybrid).** Clear-cut **rules** run first (calendar invitation, ticket or case number,
  unsubscribe footer or marketing sender, invoice or payslip). A **machine-learning model**
  (TF-IDF word and character features, then logistic regression, using scikit-learn) gives
  probabilities for all six categories. If the rule and the model disagree, or confidence is below
  0.40, the email goes to the **Review Queue**. The reason shows the matched rule or the model's
  strongest words (filler words such as 'can you' are left out of the explanation).
- **Action.** Ordered rules (auto-reply, receipt, newsletter, short thank-you, meeting,
  follow-up, request or question, information), with the ML model as fallback.
- **Priority.** A transparent **points system**: for example "needs a response" +30, urgent
  wording +30, deadline soon +30, escalation +35, overdue +35, VIP sender +30 (only if a
  reply is needed), promotion −100. A score of 60 or more is **High**; 30 or more is **Medium**.
  All weights are in `smartinbox/config.py`.
- **Deadline.** Explicit deadlines in the text are detected ("by end of day", "within 24 hours",
  "by Friday", "by 12 December", "tomorrow morning"…). Otherwise the default for the priority
  applies. Only emails needing a reply, follow-up or meeting action get a deadline. Replying in
  Gmail marks the email *Done* on the next fetch.
- **Reply drafts** are filled-in templates by default. Optionally, a large language model (via
  OpenRouter) writes a draft from the email plus SmartInbox's analysis (category, priority,
  deadline, free meeting slots). Nothing is ever sent.
- **Learning loop.** Every email a person confirms or corrects becomes a labelled example. The
  model can be retrained with them; the result is measured on emails it did not learn from, and a
  person decides whether to use it. (Simulation on synthetic data: reviewing the 38 queued emails
  raised challenge-set category accuracy from 85.7% to 90.5%.)

The classification itself is classical, explainable machine learning plus rules, not a large
language model. That keeps the core free, offline, repeatable and measurable; the language model
is used only where it adds most value (writing), and the app works fully without it.

More detail:
- [docs/brief_compliance.md](docs/brief_compliance.md): each point of the project brief, where it is answered, and what is still open.
- [docs/decision_record.md](docs/decision_record.md): the key decisions, the options behind each, how Gen-AI was used, and viva questions.
- [docs/stakeholder_engagement.md](docs/stakeholder_engagement.md): interview guide, survey and shadowing sheet to validate the pain points.
- [docs/video_script.md](docs/video_script.md): the 3-minute AS-IS to TO-BE walkthrough video, scene by scene, ready to re-record in your own voice.
- [docs/business_notes.md](docs/business_notes.md): problem, AS-IS/TO-BE, alternatives, risks, costs.
- [docs/labelling_rubric.md](docs/labelling_rubric.md): what "correct" means for each label.

---

## 9. Model results (synthetic data)

Measured with `python -m smartinbox.evaluate` (seed 42). The settings were frozen, using
cross-validation on the training emails only, before the test and challenge sets were scored once.
Full tables: [docs/model_results.md](docs/model_results.md).

| Hybrid model | Test set (175 emails, unseen templates) | Challenge set (42 hand-written emails) |
|---|---|---|
| Category accuracy | 81.1% | 85.7% |
| Action accuracy | 97.1% | 78.6% |
| Priority accuracy | 93.1% | 88.1% |
| High-priority emails caught (recall) | 100% (26 of 26) | 100% (8 of 8) |
| Sent to Review Queue | 18.3% | 28.6% |

Also measured (same synthetic sets, details in `docs/model_results.md`):
- **Automation vs human review:** at the app's confidence setting (0.40) 81.7% of test emails are
  handled automatically and 84.6% of those are fully correct; at 0.60 only 55.4% are automatic but
  100% of those are correct. The KPIs page lets you explore this trade-off.
- **Typos:** with typos in 20% of words, priority accuracy goes from 93.1% to 91.4% and High-priority
  recall from 100% to 96.2% (test set); more emails go to review, which is the safe reaction.

> ⚠️ **These are measured results on synthetic data, not real-world accuracy.** The same
> author wrote the email templates, the rules and the challenge set, so the figures are
> probably optimistic. They show the model working as designed. They do not show how
> well it would do on a real inbox.

---

## 10. Safety and privacy

- **Never sends, deletes or archives email.** There is no permission to send at all.
- In Gmail it only adds or removes **`SmartInbox/…` labels**. In Calendar it only creates or updates
  **`[SmartInbox]` events**, with no guests and no invitations.
- **Preview first, typed confirmation second**, for every write.
- **Account guard:** only the address in `SMARTINBOX_TEST_ACCOUNT` is accepted: at sign-in, each time the app connects, and the typed confirmation before a write must match it.
- **Secrets stay on your laptop:** `credentials.json`, `token.json` and `.env` are in `.gitignore` and never uploaded.
- Email data is stored locally in `data/smartinbox.db`. The Gmail & Calendar page has a button
  to forget all local Gmail data. Email content goes to a third-party AI service (OpenRouter)
  only if you set up a key **and** click **Draft with AI** for that one email.
- The synthetic emails use made-up people and reserved `.example` domains only.

To disconnect Google completely: delete `token.json` and remove SmartInbox at
<https://myaccount.google.com/permissions> (as the test account).

---

## 11. Limitations

- Trained and evaluated on **synthetic** emails only. Real accuracy is unknown until it is tested on real, consented data.
- English only. The deadline detector uses patterns and misses unusual wording or time zones.
- Retraining from Review Queue decisions is on demand and measured first; an adopted model is used only until the app restarts (it is not saved to disk).
- Gmail and Calendar ran successfully on a real test account, but not every live-checklist step has been run yet (see section 3).
- AI drafts depend on a free, shared model that can be busy; the template is then shown instead.
- Time saved and user satisfaction are **not measured**: the KPI page shows an adjustable estimate and a pilot plan.
- Google Testing-mode sign-ins expire after about 7 days.
- The Windows `.bat` files were written carefully but could only be test-run on Linux by the developer.
  Please report anything that fails.

---

## 12. Project structure

```
app.py                     Starts the app, the page menu and the theme
views/                     The seven pages (transformation, model_demo, inbox, review_queue, timeline, kpis, gmail_calendar)
.streamlit/config.toml     Theme colours and fonts
assets/                    SmartInbox icon (browser tab)
smartinbox/
  config.py                All settings (categories, priority points, deadlines, Google scopes)
  data_generator.py        Creates the 600 synthetic emails
  text_utils.py            Text cleaning helpers
  classifier.py            Category rules + ML model (hybrid)
  actions.py               Action rules
  priority.py              Priority points system
  scheduler.py             Reply-by deadlines and Timeline buckets
  pipeline.py              Runs all of the above on a set of emails
  evaluate.py              Measures accuracy, writes docs/model_results.md
  database.py              SQLite storage (emails, predictions, tracking, feedback)
  reply_suggester.py       Reply draft templates
  ai_reply.py              Optional AI reply drafts (OpenRouter), with template fallback
  kpis.py                  KPI targets, measured results and the time-saved estimate
  learning.py              Automation trade-off, retraining from reviews, typo stress test
  business_case.py         Content of the Transformation page (pain points, alternatives, TO-BE, roadmap)
  theme.py                 Light styling, page icons and headlines, process maps, tables, chart styling
  email_source.py          Reads emails from the CSV or from Gmail
  services.py, ui.py       Glue between the pages and the logic
  gmail_auth.py            One-time Google sign-in (connect_gmail.bat)
  gmail_client.py          Reads Gmail, manages labels
  labeler.py               Label preview and apply
  calendar_client.py       Calendar preview and create/update
  seed_test_inbox.py       Copies synthetic emails into the test inbox (load_test_emails.bat)
data/                      synthetic_emails.csv, challenge_set.csv (+ smartinbox.db, created locally)
scripts/                   make_challenge_set.py
tests/                     Automated tests (pytest)
docs/                      Brief compliance, decision record, stakeholder kit, Google setup guide,
                           live checklist, rubric, business notes, results, screenshots
*.bat                      Windows double-click helpers
requirements.txt           Exact package versions
.env.example               Template for your private .env settings
```

---

## 13. Mac / Linux commands

```bash
python3 -m venv .venv
```
```bash
.venv/bin/pip install -r requirements.txt
```
```bash
cp .env.example .env
```
```bash
.venv/bin/streamlit run app.py
```
```bash
.venv/bin/python -m smartinbox.gmail_auth
```
```bash
.venv/bin/python -m smartinbox.seed_test_inbox --count 40
```
```bash
.venv/bin/python -m pytest -q
```

---

*Built as an MBA Business Digital Transformation project. Synthetic data only in the public demo.*
