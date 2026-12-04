# app.py
import streamlit as st
from search import nearest, districts, landmarks, listed_hospitals
from triage import triage

st.set_page_config(page_title="Emergency Helper")
st.title("Emergency Helper")
st.link_button("Call 112", "tel:112")

# 1. Where are you?
st.subheader("Where are you?")
district = st.selectbox("District", districts())
places = landmarks(district)
i = st.selectbox(
    "A place near you",
    range(len(places)),
    format_func=lambda i: places[i][0],
)
_, lat, lon = places[i]

# 2. What happened?
st.subheader("What happened?")
text = st.text_input("Describe the incident (or leave empty and choose below)")
choice = st.radio(
    "Or choose:",
    ["hospital", "fire"],
    format_func=lambda x: {"hospital": "Hospital", "fire": "Fire station"}[x],
    horizontal=True,
)

TITLES = {"hospital": "Nearest hospitals", "fire": "Nearest fire stations"}

# 3. Get help
if st.button("Get help"):
    if text.strip():
        result = triage(text)
        needs = result["needs"]
        if result["severity"] == "CRITICAL":
            st.error("CRITICAL: call 112 first")
        st.write("Looking for:", ", ".join(needs))
    else:
        needs = [choice]

    for kind in needs:
        st.subheader(TITLES[kind])
        for r in nearest(lat, lon, kind, limit=3):
            st.markdown(f"**{r['name']}**: {r['km']} km")
            st.caption(r["phone"])

    if "hospital" in needs:
        listed = listed_hospitals(district, lat, lon)
        st.subheader(f"Hospitals with phone numbers in {district}")
        if listed:
            for name, address, phone, km in listed:
                dist = f"{km} km" if km is not None else "distance unknown"
                st.markdown(f"**{name}**: {dist}")
                st.caption(f"{phone} | {address}")
        else:
            st.info("No verified list for this district yet. Call 112.")