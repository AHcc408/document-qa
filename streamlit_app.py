import json
import urllib.error
import urllib.request

import pandas as pd
import streamlit as st

ISS_API_URL = "http://api.open-notify.org/iss-now.json"


@st.cache_data(ttl=15)
def fetch_iss_position() -> dict:
    with urllib.request.urlopen(ISS_API_URL, timeout=10) as response:
        payload = json.load(response)
    if payload.get("message") != "success":
        raise ValueError("Unexpected response from ISS location API.")
    position = payload["iss_position"]
    return {
        "latitude": float(position["latitude"]),
        "longitude": float(position["longitude"]),
        "timestamp": int(payload["timestamp"]),
    }


st.set_page_config(page_title="ISS Tracker", page_icon="🛰️", layout="wide")
st.title("🛰️ ISS Live Tracker")
st.write(
    "Track the International Space Station in real time using public location data. "
    "This app refreshes the ISS position on demand and highlights legal, public ways "
    "to learn about ISS communications."
)

with st.sidebar:
    st.header("Controls")
    refresh = st.button("Refresh ISS Position")
    st.caption("Location data courtesy of open-notify.org.")

left_column, right_column = st.columns([2, 1])

with left_column:
    st.subheader("Current Position")
    try:
        if refresh:
            fetch_iss_position.clear()
        iss_position = fetch_iss_position()
        st.map(
            pd.DataFrame(
                [{"lat": iss_position["latitude"], "lon": iss_position["longitude"]}]
            )
        )
        st.metric(
            label="Latitude",
            value=f"{iss_position['latitude']:.4f}°",
        )
        st.metric(
            label="Longitude",
            value=f"{iss_position['longitude']:.4f}°",
        )
        st.caption(
            f"Last updated (UTC): {pd.to_datetime(iss_position['timestamp'], unit='s')}"
        )
    except (urllib.error.URLError, ValueError) as error:
        st.error(
            "Unable to retrieve the latest ISS position. "
            "Please try again shortly."
        )
        st.exception(error)

with right_column:
    st.subheader("ISS Communications (Public & Legal)")
    st.info(
        "I can’t help with intercepting private or unauthorized communications. "
        "Instead, here are legal, public ways to follow ISS activity."
    )
    st.markdown(
        """
        **Public resources**
        - [NASA ISS Live Stream](https://www.nasa.gov/nasalive)
        - [ISS Mission Updates](https://www.nasa.gov/mission_pages/station/main/index.html)
        - [ARISS (Amateur Radio on the ISS)](https://www.ariss.org/)

        **Reminder**
        Always follow local laws and radio regulations. Amateur radio contacts with the ISS
        are managed through authorized programs and operators.
        """
    )
