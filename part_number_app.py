import os
import streamlit as st

def require_login():
    APP_PASSWORD = os.getenv("APP_PASSWORD", "")
    if not APP_PASSWORD:
        st.warning("APP_PASSWORD is not set on the server.")
        st.stop()

    if "authed" not in st.session_state:
        st.session_state.authed = False

    if not st.session_state.authed:
        st.title("Login")
        pwd = st.text_input("Password", type="password")
        if st.button("Sign in"):
            if pwd == APP_PASSWORD:
                st.session_state.authed = True
                st.rerun()
            else:
                st.error("Incorrect password")
        st.stop()

require_login()

import math
from fractions import Fraction
import streamlit as st

# --- Code maps (same rules you gave) ---
TYPE_CODE = {"Film": "1", "Direct thermal (DT)": "2", "Thermal transfer (TT)": "3"}

PERF_CODE = {"Perforated": "Pf", "Non-Perforated": "NP"}

CORE_FANFOLD_CODE = {
    '3" core': "03",
    '1.5" core': "15",
    '1" core': "XP",
    '0.75" core': "SP",
    "Fanfold": "FN",
    "Fanfold 4000": "F4",
    "Fanfold 5000": "F5",
    "Fanfold 1000/stack": "F1",
}

OD_CODE = {"Small": "Sm", "Large": "Lg", "X-Large": "XL", "N/A": "00"}

ADHESIVE_CODE = {
    "Permanent": "PM",
    "Freezer": "FR",
    "Ultra-removable": "UR",
    "Semi-removable": "SM",
}

ACROSS_CODE = {"1 across": "1A", "2 across": "2A", "3 across": "3A", "4 across": "4A"}

SENSOR_CODE = {"No sensor": "00", "Black/Sensor mark (BS)": "BS"}

COLOR_CODE = {
    "Blank/White": "00",
    "Yellow": "0Y",
    "Orange": "0O",
    "Bright Green": "0G",
    "Leaf/Light Green": "LR",
    "Sky/Dark Blue": "0B",
    "Light Blue/Aqua/#304": "LB",
    "Baby Blue/#290": "Bb",
    "Red/#185": "0R",
    "Light Red/#178": "LR",  # Note: same code as Leaf/Light Green per your spec
    "Purple/#2665": "Pu",
    "Violet/#527": "0V",
    "Lilac/#2635": "0L",
    "Pink/#230": "0P",
    "Brown/#463": "Br",
    "Black": "Bl",
    "Grey": "Gy",
}

def parse_inch_to_3digits(raw: str) -> str:
    """
    Converts inches to a 3-digit code:
      - 4 -> 400
      - 4.5 -> 450
      - fractions '1-5/16' or '1 5/16' or '5/16' -> decimal -> *100 -> round UP -> 3 digits
    """
    s = (raw or "").strip().lower().replace('"', "")
    s = s.replace("–", "-").replace("—", "-")
    s = " ".join(s.split())

    def parse_inch(s2: str) -> float:
        if "-" in s2:
            whole, frac = s2.split("-", 1)
            return float(whole) + float(Fraction(frac))
        if " " in s2 and "/" in s2:
            whole, frac = s2.split(" ", 1)
            return float(whole) + float(Fraction(frac))
        if "/" in s2:
            return float(Fraction(s2))
        return float(s2)

    inches = parse_inch(s)
    code = math.ceil(inches * 100)
    if code < 0 or code > 999:
        raise ValueError("Dimension out of range for 3 digits (000-999).")
    return f"{code:03d}"

def build_part_number(
    type_code: str, width3: str, length3: str, perf2: str,
    core2: str, od2: str, adhesive2: str, across2: str,
    sensor2: str, color2: str, material: str
) -> str:
    material = (material or "").strip() or "NC"
    if not (2 <= len(material) <= 5) or not material.replace(" ", "").isalnum():
        raise ValueError("Material/Supplier must be 2-5 alphanumeric characters, or blank for NC.")
    return (
        f"{type_code}"
        f"{width3}{length3}"
        f"{perf2}-"
        f"{core2}-"
        f"{od2}-"
        f"{adhesive2}-"
        f"{across2}-"
        f"{sensor2}-"
        f"{color2}-"
        f"{material}"
    )

st.set_page_config(page_title="Part Number Builder", layout="centered")
st.title("Part Number Builder")

with st.form("pn_form"):
    col1, col2 = st.columns(2)

    with col1:
        stock_type = st.selectbox("Position 1 — Type", list(TYPE_CODE.keys()))
        width_in = st.text_input('Width (inches) e.g. 4, 4.5, 1-5/16')
        perf = st.selectbox("Positions 8-9 — Perforation", list(PERF_CODE.keys()))
        od = st.selectbox("Positions 14-15 — Outer Diameter (OD)", list(OD_CODE.keys()))
        across = st.selectbox("Positions 20-21 — Labels Across", list(ACROSS_CODE.keys()))

    with col2:
        length_in = st.text_input('Length (inches) e.g. 6, 6.25, 1 5/16')
        core = st.selectbox("Positions 11-12 — Core/Fanfold", list(CORE_FANFOLD_CODE.keys()))
        adhesive = st.selectbox("Positions 17-18 — Adhesive", list(ADHESIVE_CODE.keys()))
        sensor = st.selectbox("Positions 23-24 — Sensor Mark", list(SENSOR_CODE.keys()))
        color = st.selectbox("Positions 26-27 — Color", list(COLOR_CODE.keys()))

    material = st.text_input("Positions 29-33 — Material/Supplier (2–5 chars) (blank = NC)")

    submitted = st.form_submit_button("Generate Part Number")

if submitted:
    try:
        width3 = parse_inch_to_3digits(width_in)
        length3 = parse_inch_to_3digits(length_in)

        pn = build_part_number(
            type_code=TYPE_CODE[stock_type],
            width3=width3,
            length3=length3,
            perf2=PERF_CODE[perf],
            core2=CORE_FANFOLD_CODE[core],
            od2=OD_CODE[od],
            adhesive2=ADHESIVE_CODE[adhesive],
            across2=ACROSS_CODE[across],
            sensor2=SENSOR_CODE[sensor],
            color2=COLOR_CODE[color],
            material=material,
        )

        st.success("Part number generated:")
        st.code(pn, language="text")
        st.caption("Tip: click the copy icon on the code block to copy.")
    except Exception as e:
        st.error(str(e))
