"""SmartInbox: start here.

Start the app with:   streamlit run app.py      (or double-click run_app.bat)

This file only sets up the menu; each page lives in the views/ folder.
"""

import streamlit as st

from smartinbox import theme

st.set_page_config(page_title="SmartInbox", page_icon=str(theme.FAVICON), layout="wide")
theme.inject()  # professional light styling (colours and fonts are in .streamlit/config.toml)

pages = [
    # Page icons are SmartInbox's own line icons, drawn in smartinbox/theme.py (not emojis).
    st.Page("views/transformation.py", title="Transformation", default=True),
    st.Page("views/model_demo.py", title="Model Demo"),
    st.Page("views/inbox.py", title="Inbox"),
    st.Page("views/review_queue.py", title="Review Queue"),
    st.Page("views/timeline.py", title="Timeline"),
    st.Page("views/kpis.py", title="KPIs & Insights"),
    st.Page("views/gmail_calendar.py", title="Gmail & Calendar"),
]
st.navigation(pages).run()
