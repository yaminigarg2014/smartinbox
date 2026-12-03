"""One-time Google sign-in for your TEST account.

Run it by double-clicking connect_gmail.bat (or: python -m smartinbox.gmail_auth).

What happens
  1. Your browser opens Google's sign-in page.
  2. Sign in with the separate TEST Gmail account (never your personal one).
  3. Google shows "Google hasn't verified this app" because the app is in
     Testing mode. Click "Advanced" and then "Go to SmartInbox (unsafe)".
     This is expected for a personal project.
  4. Tick both permissions (Gmail and Calendar) and click Continue.
  5. A file called token.json is saved next to app.py. The web app reads it.

Safety: if you sign in with any account other than SMARTINBOX_TEST_ACCOUNT
from your .env file, the token is thrown away and nothing is saved.
"""

from __future__ import annotations

import os
import sys

from smartinbox import config

CALENDAR_SCOPE = "https://www.googleapis.com/auth/calendar.events"


class GoogleSetupError(Exception):
    """Something the user needs to fix in their Google setup (message explains what)."""


def load_credentials():
    """Return saved credentials (refreshed if needed), or None if not connected.

    Raises GoogleSetupError if the saved sign-in has expired and must be redone.
    """
    if not config.TOKEN_FILE.exists():
        return None
    from google.auth.exceptions import RefreshError
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials

    creds = Credentials.from_authorized_user_file(str(config.TOKEN_FILE), config.GOOGLE_SCOPES)
    if creds.valid:
        return creds
    if creds.expired and creds.refresh_token:
        try:
            creds.refresh(Request())
        except RefreshError as exc:
            raise GoogleSetupError(
                "Your Google sign-in has expired (apps in Testing mode must sign in again about "
                "every 7 days). Close the app, double-click connect_gmail.bat, sign in with the "
                "test account again, then restart the app.") from exc
        config.TOKEN_FILE.write_text(creds.to_json(), encoding="utf-8")
        return creds
    raise GoogleSetupError("The saved sign-in is not usable. Run connect_gmail.bat again.")


def missing_scopes(creds) -> list[str]:
    """Permissions you did not tick on Google's consent screen."""
    granted = getattr(creds, "granted_scopes", None) or creds.scopes or []
    return [s for s in config.GOOGLE_SCOPES if s not in granted]


def build_services(creds):
    """Gmail and Calendar API clients."""
    from googleapiclient.discovery import build

    gmail = build("gmail", "v1", credentials=creds, cache_discovery=False)
    calendar = build("calendar", "v3", credentials=creds, cache_discovery=False)
    return gmail, calendar


def account_matches(connected: str, allowed: str) -> tuple[bool, str]:
    """The account guard: only the configured TEST account may be used."""
    connected, allowed = (connected or "").strip().lower(), (allowed or "").strip().lower()
    if not allowed:
        return False, ("No test account is configured. Add SMARTINBOX_TEST_ACCOUNT=your.test@gmail.com "
                       "to the .env file (see README).")
    if connected != allowed:
        return False, (f"Signed in as {connected or 'unknown'}, but the allowed test account is {allowed}. "
                       "SmartInbox will not use any other account.")
    return True, f"Connected to the test account {connected}."


def main() -> int:
    print("SmartInbox - connect your TEST Gmail account\n")
    if not config.CREDENTIALS_FILE.exists():
        print(f"ERROR: {config.CREDENTIALS_FILE.name} was not found next to app.py.\n"
              "Follow docs/GOOGLE_SETUP.md to download it from Google Cloud, rename it to "
              "credentials.json and put it in the SmartInbox folder.")
        return 1
    allowed = config.get_test_account()
    if not allowed:
        print("ERROR: no test account configured. Open the .env file in Notepad and set\n"
              "SMARTINBOX_TEST_ACCOUNT=your.test.account@gmail.com")
        return 1

    from google_auth_oauthlib.flow import InstalledAppFlow

    # Google lets people untick permissions; don't crash if they do, we check below.
    os.environ.setdefault("OAUTHLIB_RELAX_TOKEN_SCOPE", "1")
    flow = InstalledAppFlow.from_client_secrets_file(str(config.CREDENTIALS_FILE), config.GOOGLE_SCOPES)
    print(f"Your browser will open. Sign in with: {allowed}\n")
    creds = flow.run_local_server(port=0, prompt="select_account consent", login_hint=allowed,
                                  authorization_prompt_message="If the browser did not open, visit: {url}",
                                  success_message="SmartInbox is connected. You can close this tab.")

    gmail, _ = build_services(creds)
    connected = gmail.users().getProfile(userId="me").execute()["emailAddress"]
    ok, message = account_matches(connected, allowed)
    if not ok:
        print("STOPPED: " + message + "\nNothing was saved. Run this again and choose the test account.")
        return 1
    config.TOKEN_FILE.write_text(creds.to_json(), encoding="utf-8")
    print("SUCCESS: " + message)
    missing = missing_scopes(creds)
    if missing:
        print("\nWARNING: you did not tick every permission. Missing:\n  " + "\n  ".join(missing))
        if CALENDAR_SCOPE in missing:
            print("Calendar events will not work until you run this again and tick the Calendar box.")
    print(f"\nSaved {config.TOKEN_FILE.name}. You can now start the app with run_app.bat.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
