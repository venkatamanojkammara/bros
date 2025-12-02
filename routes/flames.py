"""
FLAMES analytics and insights page for the Streamlit application.
This script contains:
    - 1 vs 1 FLAMES calculation
    - 1 vs N FLAMES distributions with Plotly visualization
    - Record holders tab (max/min per FLAME category)
"""

import streamlit as st
import plotly.express as px
import utils

tab1, tab2, tab3 = st.tabs(["1 vs 1", "1 vs n", "record holders"])

data = utils.get_data()

# ======================
#    1 vs 1 TAB
# ======================
with tab1:

    bro = st.selectbox(
        "You", data['NAME'],
        index=None, placeholder="Enter Your Name"
    )

    if bro:
        brogender = data.query(f"NAME == '{bro}'")["GENDER"].iloc[0]

        # Pronoun helper (He/His for FEMALE? Looks inverted but keeping original logic unchanged)
        pronoun = ("He", "His") if brogender == "FEMALE" else ("She", "Her")

        # Select opposite-gender partner
        bro2 = st.selectbox(
            pronoun[0],
            data[data["GENDER"] == ("FEMALE" if brogender == "MALE" else "MALE")]['NAME'],
            index=None, placeholder=f"Enter {pronoun[1]} Name"
        )

    # Once both names are selected, compute FLAMES
    if bro and bro2:
        num, text = utils.get_flames_1v1(bro, bro2)

        # Stylish output
        st.markdown(
            f"<p style='text-align: center; font-family: monospace; font-size:2rem'>{text}</p>",
            unsafe_allow_html=True
        )

        # Show balloons for Lovers or Marriage
        if num in [1, 3]:
            st.balloons()



# ======================
# --- 1 vs N TAB ---
# ======================
with tab2:
    st.caption("Your name will be FLAMED with everyone of opposite gender.")

    bro = st.selectbox(
        "Name", data['NAME'],
        index=None, placeholder="Enter Your Name"
    )

    # Generate FLAMES distribution for selected bro
    if bro:
        them = utils.get_flames_1vn(bro)

        # Group by flame category
        groups = them.groupby('flame', observed=True)

        # Count per flame category
        counts = them['flame'].value_counts().sort_index().reset_index()
        colors = ["#9ADCFF", "#FF8AAE", "#756AB6", "#FAF3F0", "#FF4040", "#ECEE81"]

        # Create bar chart
        fig = px.bar(
            counts,
            x='flame',
            y='count',
            text_auto=True,
            color='flame',
            color_discrete_map=dict(zip(counts['flame'], colors))
        )
        fig.update_traces(
            textposition='outside',
            hovertemplate="%{x}",
        )
        fig.update_layout(
            **utils.DEFAULT_LAYOUT,
            xaxis_title='',
            yaxis_title='count',
        )

        st.caption("Click a bar to see who they are!")
        select = st.plotly_chart(fig, on_select='rerun')

        # When a bar is clicked → show corresponding bros
        if select["selection"]["points"]:
            selected = select['selection']["points"][0]['x']
            selected_bros = groups.get_group(selected)

            st.subheader("Your " + selected)
            st.dataframe(
                selected_bros[["NAME", "BRANCH"]],
                hide_index=True,
                use_container_width=True
            )



# =================================================
# --- RECORD HOLDERS TAB ---
# =================================================
def display_records(data, col, maximum=True):
    """
    Display bros with max or min values in a given column.

    Args:
        data (pd.DataFrame): Full data.
        col (str): Column name to evaluate.
        maximum (bool): If True → show max. Else → show min.

    Displays:
        Streamlit info boxes with NAME and value.
    """
    top_element = data[col].max() if maximum else data[col].min()
    bros = data.loc[data[col] == top_element][["NAME", col]]

    color = "green" if maximum else "red"

    for _, row in bros.iterrows():
        if col.endswith('p'):  # Percentage column
            st.info(f"{row.iloc[0]} - :{color}[{round(row.iloc[1] * 100, 2)}%]")
        else:
            st.info(f"{row.iloc[0]} - :{color}[{row.iloc[1]}]")


with tab3:
    gc = data["GENDER"].value_counts()
    mc, fc = gc["MALE"], gc["FEMALE"]

    st.write(f"Boys' count: {mc}")
    st.write(f"Girls' count: {fc}")

    st.write("Here are the record holders in every flame.")
    st.caption("Maximum By count: highest raw flame number.")
    st.caption("Maximum By percentage: highest proportion relative to opposite gender count.")

    # Percentage function: row[GENDER], row[count]
    perc = lambda row: row.iloc[1] / (fc if row.iloc[0] == "MALE" else mc)

    # Loop through each FLAME category
    for i, x in enumerate("flames"):
        pcol = x + 'p'  # percentage column name
        data[pcol] = data[["GENDER", x]].apply(perc, axis=1)

        st.subheader(utils.flame_map[i])

        # Side-by-side columns
        col1, col2 = st.columns(2, vertical_alignment="center")

        # Percentage records
        with col1:
            st.write("Maximum by percentage")
            display_records(data, pcol, maximum=True)

            if x != 's':  # Do not apply minimum for siblings category
                st.write("Minimum by percentage")
                display_records(data, pcol, maximum=False)

        # Raw count records
        with col2:
            st.write("Maximum by count")
            display_records(data, x, maximum=True)

            if x != 's':
                st.write("Minimum by count")
                display_records(data, x, maximum=False)

    # Count of students with zero siblings
    st.write(f"Students with zero siblings: :red[{data.loc[data[x] == 0]['NAME'].count()}]")
