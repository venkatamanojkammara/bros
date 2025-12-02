"""
Birthday viewer page for the Streamlit application.

This script:
- Loads bro data
- Allows the user to pick Yesterday / Today / Tomorrow
- Displays bros whose birthday falls on the selected date
- Provides WhatsApp links to send wishes (only for Today)
"""

import streamlit as st
import datetime
import utils

# Load the main bros dataset
data = utils.get_data()
today = datetime.date.today()

# Radio selector for date choice
day = st.radio(
    label="When",
    options=['Yesterday', 'Today', 'Tomorrow'],
    index=1
)

# Map labels to day offsets
delta = {"Yesterday": -1, "Today": 0, "Tomorrow": 1}

# Retrieve birthdays for the selected day
birthdays = utils.get_birthdays(
    data,
    today + datetime.timedelta(days=delta[day])
)

# For days other than today, remove WhatsApp wishing link
if delta[day] != 0:
    birthdays = birthdays.drop("WhatsApp", axis=1)

# Display the birthday table
ret = st.dataframe(
    birthdays,
    use_container_width=True,
    hide_index=True,
    column_config={
        "WhatsApp": st.column_config.LinkColumn(display_text="Wish Them!"),
        "IMG": st.column_config.ImageColumn(),
        "NAME": st.column_config.TextColumn(width="medium")
    }
)
