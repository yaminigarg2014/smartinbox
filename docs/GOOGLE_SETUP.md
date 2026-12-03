# Connecting a Gmail TEST account (about 45 minutes, once)

SmartInbox works fully **without** this. Do it only if you want to see SmartInbox
read and label emails in a real Gmail inbox and add deadlines to Google Calendar.

> **Use a brand-new, separate Gmail account for this.** Never your personal account.
> SmartInbox refuses to work with any address other than the one you put in `.env`.

Google changes its console screens from time to time, so some buttons may have
slightly different names from the ones below. The steps themselves stay the same.

---

## Step 1 – Create the test Gmail account

1. Open a **private/incognito** browser window, so you don't mix it up with your own account.
2. Go to <https://accounts.google.com/signup> and create a new account,
   e.g. `yourname.smartinbox.test@gmail.com`.
3. Write the address down. You will use it in every step below.

## Step 2 – Create a Google Cloud project (free)

1. In the same private window, signed in as the **test account**, go to
   <https://console.cloud.google.com/>.
2. Accept the terms if asked. You do **not** need to add a credit card or start a paid trial.
3. At the top, click the project picker, then **New project**. Name it `SmartInbox` and click **Create**.
4. Make sure `SmartInbox` is selected in the project picker.

## Step 3 – Turn on the Gmail and Calendar APIs

1. Menu ☰, then **APIs & Services**, then **Library**.
2. Search **Gmail API**, open it, click **Enable**.
3. Go back to the Library, search **Google Calendar API**, open it, click **Enable**.

## Step 4 – Set up the consent screen (who may sign in)

This is called **OAuth consent screen** or **Google Auth Platform**, depending on the console version.

1. Menu ☰, then **APIs & Services**, then **OAuth consent screen** (or **Google Auth Platform**). Click **Get started** if shown.
2. **App name:** `SmartInbox`. **User support email:** your test account.
3. **Audience / User type:** **External**.
4. **Contact email:** your test account. Agree to the policy and click **Create** / **Save**.
5. Open **Audience** (or the **Test users** section) and make sure the publishing status is **Testing**.
6. Under **Test users** click **Add users**, type your **test account** address and click **Save**.
   Only listed test users can sign in. That is exactly what we want.

You do not need to submit the app for verification. In Testing mode, the test users you list can use it.

## Step 5 – Create the "Desktop app" key

1. Go to **Credentials** (or **Clients** in Google Auth Platform).
2. Click **Create credentials**, then **OAuth client ID** (or **Create client**).
3. **Application type: Desktop app**. Name: `SmartInbox desktop`. Click **Create**.
4. Click **Download JSON** in the pop-up, or the ⬇ icon next to the new client.

## Step 6 – Put the key file in the SmartInbox folder

1. Find the downloaded file (named like `client_secret_123-abc.apps.googleusercontent.com.json`).
2. **Rename it to `credentials.json`.**
   - Windows trap: if file extensions are hidden, you may end up with `credentials.json.json`.
     In File Explorer click **View**, then **Show**, then tick **File name extensions** to check.
3. Move it into the SmartInbox folder, next to `app.py` and `run_app.bat`.

`credentials.json` is private. It is listed in `.gitignore`, so it is never uploaded to GitHub.

## Step 7 – Tell SmartInbox which account is the test account

1. In the SmartInbox folder, right-click `.env`, then **Open with**, then **Notepad**.
   (`setup_windows.bat` creates this file. If it is missing, copy `.env.example` and rename the copy to `.env`.)
2. Fill in the line:
   ```
   SMARTINBOX_TEST_ACCOUNT=yourname.smartinbox.test@gmail.com
   ```
3. Save and close Notepad.

## Step 8 – Sign in once

1. Double-click **`connect_gmail.bat`**. A black window opens, then your browser.
2. Choose the **test account**.
3. You will see **"Google hasn't verified this app"**. This is normal for a personal project in Testing mode.
   Click **Advanced**, then **Go to SmartInbox (unsafe)**.
4. Tick **both** boxes (Gmail and Calendar) and click **Continue**.
5. The browser says *"SmartInbox is connected"* and the black window says **SUCCESS**.
   A `token.json` file now exists in the folder. Like `credentials.json`, it is private and never uploaded.

If the black window says **STOPPED**, you signed in with a different account. Nothing was
saved. Run `connect_gmail.bat` again and pick the test account.

## Step 9 (optional) – Put synthetic emails into the test inbox

A new Gmail account is almost empty. Double-click **`load_test_emails.bat`**, then type the test
address to confirm. It imports 40 fictional emails (from the synthetic test set, which the
model never trained on), dated over the last 3 days. They are labelled
**SmartInbox Test Data**, so you can find or delete them later. Nothing is sent to anyone.

## Step 10 – Use it

Double-click **`run_app.bat`**, open **Gmail & Calendar** in the menu, and follow the numbered sections:

1. **Read and analyse emails.** This step is read-only.
2. **Label the emails in Gmail.** Check the preview, type the test address, then click **Apply labels**.
3. **Put reply-by deadlines in Google Calendar.** Check the preview, type the address, then click **Add**.

Then use `docs/LIVE_TEST_CHECKLIST.md` to record what you saw.

---

## Good to know

- **"Your sign-in has expired."** Google ends Testing-mode sign-ins after about **7 days**.
  Close the app, run `connect_gmail.bat` again and restart the app.
- **Disconnect completely:** delete `token.json`, then remove SmartInbox at
  <https://myaccount.google.com/permissions> (signed in as the test account).
- **Undo the labels:** in Gmail, open each `SmartInbox/...` label in the left menu, click ⋮, then **Remove label**.
  Removing a label never deletes the emails.
- **Undo the events:** they are named `[SmartInbox] …`. Delete them in Google Calendar like any event.
- **After your course:** delete the Google Cloud project (IAM & Admin, then Settings, then Shut down) and the test account.
- **Cost:** the Gmail and Calendar APIs are free at this scale. No billing account is needed.
