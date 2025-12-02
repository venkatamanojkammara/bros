"""
Name Insights Page

This Streamlit script provides:
- Longest and shortest names based on character count.
- Bar chart of the top occurring subnames.
- Character frequency distribution across all names.

It uses data from utils.get_data() and utils.get_name_counts().
"""

import streamlit as st
import plotly.express as px
import utils

# Load dataset
data = utils.get_data()

# ======================================================================
#       LONGEST NAME & SHORTEST NAME
# ======================================================================

col1, col2 = st.columns(2, vertical_alignment='center')

with col1:
    st.subheader("Longest Name")
    # Identify the longest NAME in the dataset
    longest_name = data.iloc[data["NAME"].str.len().idxmax()]['NAME']
    st.info(f"{longest_name} - :green[{len(longest_name)} chars]")

with col2:
    st.subheader("Shortest Name")
    # Identify the shortest NAME in the dataset
    shortest_name = data.iloc[data["NAME"].str.len().idxmin()]['NAME']
    st.info(f"{shortest_name} - :green[{len(shortest_name)} chars]")


# ======================================================================
#       TOP SUBNAME FREQUENCY
# ======================================================================

st.subheader("Top Names")
st.write("This shows count of top subnames.")

# name_freq: list of (subname, count)
# char_freq: list of (character, count)
name_freq, char_freq = utils.get_name_counts()

# Select top 20 most common subnames
top_names = name_freq[:20]

# Bar chart for top subnames
fig = px.bar(
    x=[name for name, _ in top_names],
    y=[count for _, count in top_names],
    text_auto=True
)

fig.update_traces(
    textposition="outside",
    textfont_size=14
)

fig.update_layout(
    **utils.DEFAULT_LAYOUT,
    xaxis_title='',
    yaxis_title='',
    yaxis_showgrid=False
)

st.plotly_chart(fig)


# ======================================================================
#       CHARACTER COUNT
# ======================================================================

st.subheader("Character Count")
st.write("This shows count of each character in all names combined.")

# Bar chart for character frequency
fig = px.bar(
    x=[name for name, _ in char_freq],
    y=[count for _, count in char_freq],
    text_auto=True
)

fig.update_traces(
    textposition="outside"
)

fig.update_layout(
    **utils.DEFAULT_LAYOUT,
    xaxis_title='',
    yaxis_title='',
    yaxis_showgrid=False
)

st.plotly_chart(fig)
