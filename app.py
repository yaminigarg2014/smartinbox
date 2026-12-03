"""SmartInbox – start here.

Start the app with:   streamlit run app.py      (or double-click run_app.bat)

This file only sets up the menu; each page lives in the views/ folder.
"""

import streamlit as st

st.set_page_config(page_title="SmartInbox", page_icon="📬", layout="wide")

pages = [
    st.Page("views/model_demo.py", title="Model Demo", icon="📬", default=True),
    st.Page("views/inbox.py", title="Inbox", icon="📥"),
    st.Page("views/review_queue.py", title="Review Queue", icon="🧐"),
    st.Page("views/timeline.py", title="Timeline", icon="🗓️"),
    st.Page("views/gmail_calendar.py", title="Gmail & Calendar", icon="🔗"),
]
st.navigation(pages).run()
