"""
Face comparison page for the Streamlit application.

This script:
- Lets users choose comparison type (everyone, opposite gender, celebrities)
- Captures an image via webcam
- Identifies the closest matching bro using face recognition
- Optionally switches prediction to opposite gender group
- Displays confidence and image or a Google search link
"""

import streamlit as st
import utils

# Options shown to the user (mapping internal keys -> display labels)
options = {
    "all": "Everyone",
    "opp": "Opposite Gender",
    "pop": "Celebrities"
}

# User selection dropdown
vs = st.selectbox("bros to compare with", options.values())

# Boolean flags for which option was selected
selected = {x: (vs == options[x]) for x in options}

# Determine which dataset to use: main bros or celebrity dataset
if not selected["pop"]:
    data = utils.get_data()[['enc', "GENDER", "NAME", "ID"]]
else:
    data = utils.get_famous_bros()

# Capture image via webcam
img = st.camera_input("Take a photo")

# If user has taken a photo
if img:
    predicted_bro = utils.get_bro_from_image(img, data)

    # If face was detected and matched
    if predicted_bro:

        # If user wants opposite gender comparison, override prediction
        if selected["opp"]:
            brogender = predicted_bro['GENDER']

            # Filter data to only opposite gender entries
            data = data[data["GENDER"] == ("MALE" if brogender == "FEMALE" else "FEMALE")]

            # Use the previously computed distance column to find closest match
            mindex = data["DISTANCE"].idxmin()
            predicted_bro = data.loc[mindex]

        # Display results side-by-side
        col1, col2 = st.columns(2, vertical_alignment="center")
        with col1:
            # Show confidence
            st.write(f"I'm {100 - round(predicted_bro['DISTANCE'] * 100, 2)}% sure that")
            
            # Show predicted name, formatted
            st.header(
                f"You're{' looking like ' if not selected['all'] else ' '}:blue[{predicted_bro['NAME'].title()}]"
            )

        with col2:
            # Show image or Google search button
            if not selected["pop"]:
                st.image(utils.get_image(predicted_bro['ID']))
            else:
                st.link_button("Who?", f"https://www.google.com/search?q={predicted_bro['NAME']}")

    else:
        # When no face was identified in the photo
        st.write("No face detected.")
