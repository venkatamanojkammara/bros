"""
Dynamic insights loader for the Streamlit application.
This script:
- Lets the user choose an attribute (Names, Birthdays, Place, GPA)
- Dynamically loads the corresponding module inside routes/insights/
- Clears the module from sys.modules to ensure it reloads fresh every time
"""

import importlib
import sys
import streamlit as st

attribute_module_map = {
    "Names": "name",
    "Birthdays": "dob",
    "Place": "place",
    "GPA": "gpa"
}

st.write("Here, You will uncover hidden truths that lie within the data")
st.write("First, choose an attribute")

selected_attr = st.selectbox("Attribute", attribute_module_map.keys(), index=None)

st.divider()

if selected_attr:
    module = attribute_module_map[selected_attr]

    sys.modules.pop(f"routes.insights.{module}", "")

    importlib.import_module(f"routes.insights.{module}")

    st.caption("More to come.")
