"""
Main application file for the Streamlit multipage app.
This script:
    - Loads global CSS styles
    - Registers multiple pages under different categories
    - Runs the selected page using Streamlit's navigation system
"""

import streamlit as st
from styles import CSS

st.markdown(f"<style>{CSS}</style>", unsafe_allow_html=True)

pg = st.navigation({
    "Serious": [
        st.Page("routes/search.py", title="Search", icon="⚡"),
        st.Page("routes/birthdays.py", title="Birthdays", icon="🩷"),
        st.Page("routes/insights.py", title="Insights", icon="☀️"),
    ],
    "Fun": [
        st.Page("routes/flames.py", title="Flames", icon="🔥"),
        st.Page("routes/cheese.py", title="Cheese", icon="🐗")
    ]
})

pg.run()
