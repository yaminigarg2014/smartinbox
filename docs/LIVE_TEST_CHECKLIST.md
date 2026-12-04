# Live test checklist: Gmail and Calendar on your Windows laptop

The automated tests check the Gmail and Calendar logic against **fake** Google
services and Google's official API definitions. They cannot prove that a real
Google account behaves the same way. That is what this checklist is for.

**Status: PARTLY RUN (4 Dec 2026, reported by the project owner).** Steps 1 to 6, 9 to 13, 15 and 17
passed; steps 7, 8, 14, 16 and 18 to 20 are not run yet. Only mark a step "Pass" if you saw it happen.
If something fails, write down the exact message.

Date tested: ______  Windows version: ______  Python version (`py --version`): ______

| # | Step | Expected result | Result (Pass/Fail + notes) |
|---|------|-----------------|----------------------------|
| 1 | Double-click `setup_windows.bat` | Ends with "SUCCESS - setup is complete" | |
| 2 | Double-click `run_app.bat` | Browser opens SmartInbox at http://localhost:8501 within ~30 s | |
| 3 | Model Demo page, pick an example, click **Analyse email** | Category, priority, action, deadline and reasons appear | |
| 4 | `run_tests.bat` | Ends with "187 passed" (or the number shown in the README) | |
| 5 | Finish `docs/GOOGLE_SETUP.md` steps 1 to 7 | `credentials.json` and `.env` are in the folder | |
| 6 | `connect_gmail.bat`, sign in with the TEST account | Window shows "SUCCESS: Connected to the test account …" | |
| 7 | Run `connect_gmail.bat` again but choose a DIFFERENT Google account | Window shows "STOPPED"; nothing is saved | |
| 8 | Run `connect_gmail.bat` again with the test account | SUCCESS again | |
| 9 | `load_test_emails.bat`, type the address | "Done: imported 40 emails"; they appear in the test Gmail inbox | |
| 10 | App → Gmail & Calendar | Green "Connected to the test account" message | |
| 11 | Section 1: **Fetch & analyse** | "Analysed N emails"; nothing changes in Gmail | |
| 12 | Inbox page → sidebar **Gmail test account** | The fetched emails are listed with labels and reasons | |
| 13 | Section 2: label preview | Table of labels to add; the **Apply** button is greyed out | |
| 14 | Type a wrong address | Button stays greyed out | |
| 15 | Type the test address, click **Apply labels in Gmail** | Success message; `SmartInbox/…` labels appear in Gmail's left menu and on the emails | |
| 16 | Click Apply again (refresh page first) | "All SmartInbox labels in Gmail are up to date" (no duplicates) | |
| 17 | Section 3: Calendar preview, type address, **Add to Google Calendar** | `[SmartInbox] Reply: …` events appear in the test account's Google Calendar, with no guests | |
| 18 | Add to Calendar again | Same events are updated, not duplicated | |
| 19 | In Gmail, reply to one fetched email, then Fetch again | That email shows Status = Done on the Timeline | |
| 20 | Delete `token.json`, reload the Gmail & Calendar page | Checklist shows the "Signed in once" step as missing | |

**Overall result:** ______ steps passed out of 20.
