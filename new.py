"""Streamlit frontend for the NYC Airbnb Room Type Predictor.

Run with:  streamlit run app.py
"""
import os
import random
from html import escape

import requests
import streamlit as st

# ============================================================
# CONFIG
# ============================================================
# API_BASE_URL = os.getenv(
#     "API_BASE_URL", "https://nyc-airbnb-room-type-predictor.onrender.com"
# ).rstrip("/")
API_BASE_URL = os.getenv("API_BASE", "http://127.0.0.1:8000").rstrip("/")   
PREDICT_ENDPOINT = f"{API_BASE_URL}/predict"
HEALTH_ENDPOINT = f"{API_BASE_URL}/"

# Alphabetical, the same order as sklearn's model.classes_
ROOM_CLASSES = ["Entire home/apt", "Private room", "Shared room"]
# (window rows, window columns, building height in %)
BUILDINGS = {
    "Entire home/apt": (6, 2, 100),
    "Private room": (4, 2, 68),
    "Shared room": (2, 2, 42),
}
BOROUGHS = ["Manhattan", "Brooklyn", "Queens", "Bronx", "Staten Island"]

EXAMPLES = [
    dict(latitude=40.7484, longitude=-73.9857, price=120, minimum_nights=2,
         number_of_reviews=84, reviews_per_month=2.3,
         calculated_host_listings_count=1, availability_365=210,
         neighbourhood_group="Manhattan", neighbourhood="Midtown"),
    dict(latitude=40.6782, longitude=-73.9442, price=55, minimum_nights=1,
         number_of_reviews=210, reviews_per_month=4.1,
         calculated_host_listings_count=3, availability_365=300,
         neighbourhood_group="Brooklyn", neighbourhood="Bedford-Stuyvesant"),
    dict(latitude=40.7282, longitude=-73.7949, price=38, minimum_nights=3,
         number_of_reviews=12, reviews_per_month=0.6,
         calculated_host_listings_count=1, availability_365=90,
         neighbourhood_group="Queens", neighbourhood="Flushing"),
]

st.set_page_config(
    page_title="Room Type Predictor · NYC Airbnb", page_icon="🏙️", layout="wide"
)

# ============================================================
# STYLES
# ============================================================
SKYLINE_SVG = (
    "data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='900' height='300'%3E"
    "%3Cg fill='%23141B30'%3E"
    + "".join(
        f"%3Crect x='{x}' y='{y}' width='{w}' height='{300 - y}'/%3E"
        for x, y, w in [
            (0, 140, 60), (55, 100, 45), (95, 170, 50), (150, 60, 40), (195, 120, 55),
            (255, 150, 45), (305, 40, 38), (348, 110, 60), (412, 170, 42), (458, 80, 50),
            (512, 150, 55), (572, 55, 40), (616, 130, 48), (668, 170, 50), (722, 95, 42),
            (768, 150, 55), (827, 115, 40), (868, 165, 32),
        ]
    )
    + "%3C/g%3E%3C/svg%3E"
)

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;600;700&family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@400;500;600&display=swap');

:root {
  --bg-deep:#0B0F1A; --bg-panel:#131A2C; --bg-raised:#1A2340; --bg-input:#0F1526;
  --amber:#FFB454; --glow:rgba(255,180,84,.55); --teal:#4FD1C5; --rose:#FF6B6B;
  --text:#EDEDF2; --muted:#8B92A8; --faint:#5A6079;
  --border:rgba(255,255,255,.08); --strong:rgba(255,255,255,.16);
}

.stApp { background: radial-gradient(ellipse 80% 50% at 50% -10%, rgba(255,180,84,.08), transparent 60%), var(--bg-deep); }
header[data-testid="stHeader"] { background: transparent; }
.block-container { max-width:1180px; padding:72px 24px 48px; position:relative; z-index:2; }
.stApp p, .stApp label { font-family:'Inter',sans-serif; }

.skyline { position:fixed; inset:0; z-index:0; pointer-events:none; overflow:hidden; }
.skyline::before { content:""; position:absolute; left:0; right:0; bottom:0; height:46vh; min-height:260px;
  background:url("__SKYLINE__") repeat-x bottom / 900px 100%; opacity:.9; }
.light { position:absolute; background:var(--amber); box-shadow:0 0 6px 1px var(--glow); animation:twinkle ease-in-out infinite; }
@keyframes twinkle { 0%,100% {opacity:.15} 50% {opacity:.9} }

.hero { max-width:640px; margin-bottom:36px; }
.eyebrow { font:12px 'JetBrains Mono',monospace !important; letter-spacing:.14em; text-transform:uppercase; color:var(--teal); }
.headline { font:600 clamp(34px,5vw,52px)/1.08 'Space Grotesk',sans-serif; color:var(--text); margin:0 0 20px; }
.subhead { font-size:16px; line-height:1.6; color:var(--muted); max-width:520px; }

.st-key-form_panel, .st-key-result_panel {
  background:linear-gradient(180deg,var(--bg-panel) 60%,var(--bg-raised));
  border:1px solid var(--border); border-radius:14px; padding:28px; }
[data-testid="stForm"] { border:none; padding:0; }
.panel-title { font:600 19px 'Space Grotesk',sans-serif; color:var(--text); }
.legend { font:11px 'JetBrains Mono',monospace; letter-spacing:.1em; text-transform:uppercase; color:var(--faint); padding-top:8px; }

.stApp input { font-family:'JetBrains Mono',monospace; }
[data-testid="stFormSubmitButton"] button {
  background:linear-gradient(135deg,var(--amber),#E8974C); border:none; border-radius:8px; padding:12px 20px;
  box-shadow:0 8px 24px -8px rgba(255,180,84,.5); }
[data-testid="stFormSubmitButton"] button p { color:#17130A; font:600 15px 'Space Grotesk',sans-serif; }
.st-key-example_btn button { border-radius:999px; background:transparent; border:1px solid var(--strong); }

.status { font:11px 'JetBrains Mono',monospace; color:var(--faint); text-align:right; }
.status i { display:inline-block; width:7px; height:7px; border-radius:50%; margin-right:7px; }
.status.online i { background:var(--teal); box-shadow:0 0 6px 1px rgba(79,209,197,.4); }
.status.offline i { background:var(--rose); box-shadow:0 0 6px 1px rgba(255,107,107,.5); }

.empty { text-align:center; color:var(--faint); padding:40px 12px 20px; font-size:14px; }
.minis { display:flex; justify-content:center; align-items:flex-end; gap:8px; height:90px; margin-bottom:22px; }
.minis div { width:28px; background:var(--bg-raised); border:1px solid var(--border); border-radius:3px 3px 0 0; opacity:.6; }

.most { font:11px 'JetBrains Mono',monospace; letter-spacing:.1em; text-transform:uppercase; color:var(--faint); }
.name { font:600 30px 'Space Grotesk',sans-serif; color:var(--amber); margin-bottom:28px; }
.buildings { display:flex; justify-content:center; gap:40px; height:150px; border-bottom:1px solid var(--border); margin-bottom:44px; }
.col { position:relative; height:100%; display:flex; align-items:flex-end; }
.building { width:56px; display:grid; grid-template-columns:repeat(2,1fr); grid-auto-rows:10px; gap:4px; padding:6px;
  align-content:start; overflow:hidden; box-sizing:border-box; border:1px solid var(--strong); border-radius:4px 4px 0 0;
  background:linear-gradient(180deg,#1C2440,#141A30); animation:grow .9s cubic-bezier(.16,1,.3,1) both; }
.building.top { box-shadow:0 0 22px -4px var(--glow); }
.win { background:rgba(255,255,255,.06); border-radius:1px; }
.win.lit { animation:lit .4s ease forwards; }
.caption { position:absolute; bottom:-26px; left:50%; transform:translateX(-50%); white-space:nowrap;
  font:10.5px 'JetBrains Mono',monospace; color:var(--faint); }
@keyframes grow { from {height:18%} }
@keyframes lit { to { background:var(--amber); box-shadow:0 0 5px var(--glow); } }

.row { display:flex; justify-content:space-between; font-size:13.5px; color:var(--muted); margin-bottom:8px; }
.row.top { color:var(--amber); }
.track { height:6px; border-radius:999px; background:var(--bg-input); overflow:hidden; margin-bottom:16px; }
.fill { height:100%; border-radius:999px; background:linear-gradient(90deg,var(--teal),var(--amber)); animation:fill 1s cubic-bezier(.16,1,.3,1); }
@keyframes fill { from {width:0} }

.footer { text-align:center; font-size:12px; color:var(--faint); margin-top:40px; }

@media (prefers-reduced-motion: reduce) {
  .light, .building, .win.lit, .fill { animation-duration:.001ms !important; animation-delay:0s !important; animation-iteration-count:1 !important; }
}
</style>
""".replace("__SKYLINE__", SKYLINE_SVG)


def html(content: str) -> None:
    st.markdown(content, unsafe_allow_html=True)


def skyline() -> str:
    rng = random.Random(7)  # fixed seed so lights don't jump on every rerun
    lights = []
    for _ in range(42):
        size = rng.choice([2, 3])
        lights.append(
            f'<div class="light" style="width:{size}px;height:{size}px;'
            f"left:{rng.uniform(0, 100):.1f}%;bottom:{rng.uniform(8, 40):.1f}vh;"
            f"animation-delay:{rng.uniform(0, 5):.1f}s;"
            f'animation-duration:{rng.uniform(3.5, 6.5):.1f}s"></div>'
        )
    return f'<div class="skyline">{"".join(lights)}</div>'


# ============================================================
# API
# ============================================================
@st.cache_data(ttl=30, show_spinner=False)
def api_online() -> bool:
    try:
        return requests.get(HEALTH_ENDPOINT, timeout=5).ok
    except requests.RequestException:
        return False


def parse_response(data: dict) -> dict:
    """Turn the API response into {"predicted": str, "probs": {class: float}}."""
    predicted = data.get("prediction", data.get("Predicted_room_type"))
    probs = data.get("probability", data.get("Probability"))
    classes = data.get("classes", ROOM_CLASSES)

    if predicted is None:
        raise ValueError("The API response has no prediction in it.")
    if not isinstance(probs, list) or len(probs) != len(classes):
        # Show the prediction, but never invent probabilities
        return {"predicted": predicted, "probs": None}
    return {"predicted": predicted, "probs": dict(zip(classes, probs))}


def predict(payload: dict) -> dict:
    # Long timeout: a sleeping free-tier server can be slow to wake
    res = requests.post(PREDICT_ENDPOINT, json=payload, timeout=90)
    if not res.ok:
        try:
            detail = res.json()["detail"]
            if isinstance(detail, list):
                detail = " ".join(
                    f"{d.get('loc', [''])[-1]}: {d.get('msg', '')}." for d in detail
                )
        except (ValueError, KeyError, TypeError):
            detail = f"Request failed ({res.status_code})."
        raise ValueError(detail)
    return parse_response(res.json())


# ============================================================
# RESULT RENDERING
# ============================================================
def result_html(result: dict) -> str:
    predicted, probs = result["predicted"], result["probs"]
    out = (
        '<div class="most">Most likely</div>'
        f'<div class="name">{escape(str(predicted))}</div>'
    )
    if probs is None:
        return out

    out += '<div class="buildings">'
    for label, prob in probs.items():
        rows, cols, height = BUILDINGS.get(label, (4, 2, 68))
        total = rows * cols
        lit = round(total * prob)
        windows = "".join(
            f'<div class="win lit" style="animation-delay:{0.3 + 0.06 * i:.2f}s"></div>'
            if i < lit else '<div class="win"></div>'
            for i in range(total)
        )
        top = " top" if label == predicted else ""
        out += (
            f'<div class="col"><div class="building{top}" style="height:{height}%">'
            f'{windows}</div><div class="caption">{escape(label)}</div></div>'
        )
    out += "</div>"

    for label, prob in sorted(probs.items(), key=lambda kv: kv[1], reverse=True):
        top = " top" if label == predicted else ""
        out += (
            f'<div class="row{top}"><span>{escape(label)}</span><span>{prob:.0%}</span></div>'
            f'<div class="track"><div class="fill" style="width:{prob * 100:.1f}%"></div></div>'
        )
    return out


EMPTY_HTML = (
    '<div class="empty"><div class="minis"><div style="height:44px"></div>'
    '<div style="height:68px"></div><div style="height:90px"></div></div>'
    "Fill in the listing details and predict to see the city light up.</div>"
)


# ============================================================
# PAGE
# ============================================================
def load_example() -> None:
    index = st.session_state.get("example_index", 0)
    st.session_state.update(EXAMPLES[index % len(EXAMPLES)])
    st.session_state.example_index = index + 1


st.session_state.setdefault("availability_365", 180)

html(CSS)
html(skyline())
html(
    '<div class="hero"><p class="eyebrow">NYC Airbnb · Room Type Predictor</p>'
    '<div class="headline">What kind of stay<br>is this listing?</div>'
    '<p class="subhead">Enter a listing\'s details and the model will predict whether it\'s an '
    "entire home, a private room, or a shared room — the way the city lights up differently "
    "behind each kind of door.</p></div>"
)

form_col, result_col = st.columns([1.05, 0.95], gap="medium")

with form_col, st.container(key="form_panel"):
    title_col, button_col = st.columns([2, 1], vertical_alignment="center")
    with title_col:
        html('<div class="panel-title">Listing details</div>')
    button_col.button("Try an example", key="example_btn", on_click=load_example,
                      width="stretch")

    with st.form("predict_form", border=False):
        html('<div class="legend">Location</div>')
        a, b = st.columns(2)
        a.number_input("Latitude", -90.0, 90.0, value=None, format="%.6f",
                       placeholder="40.7128", key="latitude")
        b.number_input("Longitude", -180.0, 180.0, value=None, format="%.6f",
                       placeholder="-74.0060", key="longitude")
        a, b = st.columns(2)
        a.selectbox("Borough", BOROUGHS, index=None,
                    placeholder="Choose a borough", key="neighbourhood_group")
        b.text_input("Neighbourhood", placeholder="e.g. Williamsburg", key="neighbourhood")

        html('<div class="legend">Pricing &amp; stay</div>')
        a, b = st.columns(2)
        a.number_input("Price per night (USD)", min_value=1, value=None, step=1,
                       placeholder="150", key="price")
        b.number_input("Minimum nights", 1, 365, value=None, step=1,
                       placeholder="3", key="minimum_nights")
        st.slider("Days available per year", 0, 365, key="availability_365")

        html('<div class="legend">Reviews &amp; host</div>')
        a, b = st.columns(2)
        a.number_input("Total reviews", min_value=0, value=None, step=1,
                       placeholder="24", key="number_of_reviews")
        b.number_input("Reviews per month", min_value=0.0, value=None, step=0.01,
                       placeholder="1.2", key="reviews_per_month")
        st.number_input("Listings by this host", min_value=0, value=None, step=1,
                        placeholder="1", key="calculated_host_listings_count")

        submitted = st.form_submit_button("Predict room type", width="stretch")
    error_slot = st.empty()

if submitted:
    payload = {name: st.session_state[name] for name in EXAMPLES[0]}
    payload["neighbourhood"] = (payload["neighbourhood"] or "").strip()
    missing = [k.replace("_", " ") for k, v in payload.items() if v is None or v == ""]

    if missing:
        error_slot.error("Please fill in: " + ", ".join(missing) + ".")
    else:
        st.session_state.pop("result", None)  # don't leave a stale prediction up
        try:
            with error_slot, st.spinner("Predicting…"):
                st.session_state.result = predict(payload)
        except requests.ConnectionError:
            error_slot.error("Can't reach the prediction API. Check that the server is running.")
        except requests.Timeout:
            error_slot.error("The API took too long to respond. Try again in a moment.")
        except (requests.RequestException, ValueError) as exc:
            error_slot.error(str(exc))

with result_col, st.container(key="result_panel"):
    title_col, status_col = st.columns([1, 1], vertical_alignment="center")
    with title_col:
        html('<div class="panel-title">Prediction</div>')
    with status_col:
        state, text = ("online", "API connected") if api_online() else ("offline", "API unreachable")
        html(f'<div class="status {state}"><i></i>{text}</div>')

    result = st.session_state.get("result")
    html(result_html(result) if result else EMPTY_HTML)
    if result and result["probs"] is None:
        st.warning("The API didn't return one probability per class. "
                   "Update the /predict route in main.py and redeploy.")

html('<div class="footer">Model served via FastAPI &amp; scikit-learn · '
     "trained on NYC Airbnb listing data</div>")




