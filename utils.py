"""
Utility functions for data retrieval, birthday lookup, FLAMES calculation,
name frequency analysis, and face recognition used in the Streamlit application.
"""

from collections import Counter, defaultdict
from string import ascii_lowercase, ascii_uppercase
import datetime
import requests
import streamlit as st
import pandas as pd
import joblib
import face_recognition

pd.options.mode.copy_on_write = True

IMAGE_URL = "https://raw.githubusercontent.com/pythonista69/r20/main/images/"
DEFAULT_LAYOUT = dict(
    dragmode=False,
    hovermode=False,
    showlegend=False
)
today = datetime.date.today()


def calculate_age(dob):
    """
    Calculate age from a date of birth.
    Args:
        dob (datetime.date): Date of birth.
    Returns:
        int: Current age in years.
    """
    return (today.year - dob.year - ((dob.month, dob.day) > (today.month, today.day)))


@st.cache_data
def get_data():
    """
    Load the bros dataset from disk.
        - Computes AGE for each record.
        - Creates IMG column with profile image URLs.
    Returns:
        pd.DataFrame: Dataset with additional AGE and IMG columns.
    """
    data = joblib.load("data")
    data['AGE'] = data["DOB"].apply(calculate_age)
    data["IMG"] = data["ID"].apply(lambda x: f"{IMAGE_URL}{x}.jpg")
    return data


@st.cache_data
def get_famous_bros():
    """
    Load famous bros dataset.
    Returns:
        Any: The object stored inside 'famousbros' (likely a dict/list).
    """
    return joblib.load("famousbros")


@st.cache_data
def get_image(ID):
    """
    Retrieve the image binary for a given bro ID.
    Args:
        ID (str/int): Bro's ID.
    Returns:
        bytes | str: Image binary if found, otherwise URL of fallback image.
    """
    res = requests.get(f"{IMAGE_URL}{ID}.jpg")
    return res.content if res.ok else IMAGE_URL + "not_found.jpg"


def get_birthdays(data, date):
    """
    Retrieve bros whose birthday falls on the given date.
    Args:
        data (pd.DataFrame): Full bros dataset.
        date (datetime.date): Date to filter birthdays.
    Returns:
        pd.DataFrame: Table containing IMG, NAME, BRANCH, WhatsApp link.
    """
    birthdays = data[
        (data.DOB.dt.month == date.month) &
        (data.DOB.dt.day == date.day)
    ]
    wish = "Happy Birthday! ✨"

    birthdays["WhatsApp"] = birthdays["PHONE"].apply(
        lambda x: f"https://wa.me/91{x}?text={wish}"
    )
    birthdays = birthdays.loc[:, ['IMG', 'NAME', 'BRANCH', "WhatsApp"]].reset_index(drop=True)
    birthdays.index += 1
    return birthdays


flame_map = {
    0: "Friends",
    1: "Lovers",
    2: "Affection",
    3: "Marriage",
    4: "Enemies",
    5: "Siblings",
}


def get_flames_1v1(s1, s2):
    """
    Compute the FLAMES result between two names.
    Args:
        s1 (str): First name.
        s2 (str): Second name.
    Returns:
        tuple:
            - int: FLAMES index (0–5)
            - str: FLAMES meaning (Friends, Lovers, etc.)
    """
    c1 = Counter(s1.lower())
    c2 = Counter(s2.lower())
    num = sum([abs(c1[x] - c2[x]) for x in ascii_lowercase]) - 1
    arr = [0, 1, 2, 3, 4, 5]
    i = 0
    while len(arr) > 1:
        i = (i + num) % len(arr)
        arr.pop(i)
    return arr[0], flame_map[arr[0]]


def get_flames_1vn(bro):
    """
    Compute FLAMES result between one bro and all opposite-gender bros.
    Args:
        bro (str): Name of the bro for whom FLAMES must be calculated.
    Returns:
        pd.DataFrame: Contains NAME, BRANCH, flame category for each opposite gender bro.
    """
    data = get_data()
    g = data[data['NAME'] == bro].iloc[0, 2]

    them = data.loc[
        data["GENDER"] == ('FEMALE' if g == 'MALE' else 'MALE'),
        ['NAME', 'BRANCH']
    ]

    them['flame'] = them.apply(
        lambda s1: get_flames_1v1(bro, s1["NAME"])[1],
        axis=1
    )
    them['flame'] = them['flame'].astype("category")
    them['flame'] = them['flame'].cat.set_categories(flame_map.values())
    return them


@st.cache_data
def get_name_counts():
    """
    Calculate:
    - Subname frequency (middle/last names)
    - Character frequency (A–Z)
    Returns:
        tuple:
            - list[tuple[str, int]]: Subnames sorted in decreasing frequency.
            - list[tuple[str, int]]: Character counts for A–Z.
    """
    freq_by_subname = defaultdict(int)
    freq_by_char = {x: 0 for x in ascii_uppercase}

    for name in get_data()["NAME"]:
        for sub in name.split()[1:]:
            if len(sub) > 1:
                freq_by_subname[sub] += 1

        for c in name:
            if c in freq_by_char:
                freq_by_char[c] += 1

    return (
        sorted(freq_by_subname.items(), key=lambda x: x[1])[::-1],
        list(freq_by_char.items())
    )


def get_bro_from_image(img, data: pd.DataFrame):
    """
    Predict a bro from an uploaded image using face recognition.
    Args:
        img (file-like):
            Uploaded image file (passed directly to face_recognition loader).
        data (pd.DataFrame):
            Dataset containing a column named 'enc' holding face encodings.
    Returns:
        dict | None:
            - If face is detected: dictionary of the matching bro (lowest distance).
            - If no face detected: None.
    """
    data.rename(columns={"enc": "ENCODINGS"}, inplace=True)
    data.dropna(subset=["ENCODINGS"], inplace=True)

    img = face_recognition.load_image_file(img)
    enc = face_recognition.face_encodings(img)

    if enc:
        data['DISTANCE'] = data["ENCODINGS"].apply(
            lambda e: face_recognition.face_distance([e], enc[0])[0]
        )
        mindex = data["DISTANCE"].idxmin()
        return data.loc[mindex].to_dict()

    return None
