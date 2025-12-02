"""
District & Category Breakdown Visualization

This Streamlit module:
- Loads student data
- Allows the user to group students by DISTRICT and another category
- Displays the distribution using a Sunburst chart (Plotly)
"""

import streamlit as st
import plotly.express as px
import utils

# Load the dataset
data = utils.get_data()

# ======================================================================
#          DISTRICT-BASED DISTRIBUTION (SUNBURST CHART)
# ======================================================================

st.subheader("No. of Students by District and ...")

# Fixing a known data inconsistency
# (Row 1093 has incorrect or missing mandal — patched to 'BANGLORE')
data.loc[1093, 'MANDAL'] = 'BANGLORE'

# User selects the secondary grouping attribute
vs = st.selectbox("and?", ["MANDAL", "GENDER"])

# Sunburst chart showing hierarchical distribution:
# Level 1 → District
# Level 2 → Selected Category (Mandal / Gender)
fig = px.sunburst(
    data,
    path=["DISTRICT", vs],
    width=800,
    height=800
)

fig.update_traces(
    hovertemplate="%{label}<br>Count: %{value}"
)

fig.update_layout(
    dragmode=False,
    hoverlabel={"font_size": 20}
)

# Display chart
st.plotly_chart(fig)
