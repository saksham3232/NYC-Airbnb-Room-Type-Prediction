import streamlit as st
import requests
import os

# ============================================================
# CONFIG
# ============================================================
API_BASE_URL = os.getenv(
    "API_BASE_URL", "http://127.0.0.1:8000"
).rstrip("/")
PREDICT_ENDPOINT = f"{API_BASE_URL}/predict"
HEALTH_ENDPOINT = f"{API_BASE_URL}/"

ROOM_CLASSES = [
    {"key": "Entire home/apt", "label": "Entire home/apt", "rows": 6, "cols": 2, "height": 140},
    {"key": "Private room", "label": "Private room", "rows": 4, "cols": 2, "height": 95},
    {"key": "Shared room", "label": "Shared room", "rows": 2, "cols": 2, "height": 58},
]

EXAMPLES = [
    {
        "latitude": 40.7484, "longitude": -73.9857, "price": 120, "minimum_nights": 2,
        "number_of_reviews": 84, "reviews_per_month": 2.3, "calculated_host_listings_count": 1,
        "availability_365": 210, "neighbourhood_group": "Manhattan", "neighbourhood": "Midtown",
    },
    {
        "latitude": 40.6782, "longitude": -73.9442, "price": 55, "minimum_nights": 1,
        "number_of_reviews": 210, "reviews_per_month": 4.1, "calculated_host_listings_count": 3,
        "availability_365": 300, "neighbourhood_group": "Brooklyn", "neighbourhood": "Bedford-Stuyvesant",
    },
    {
        "latitude": 40.7282, "longitude": -73.7949, "price": 38, "minimum_nights": 3,
        "number_of_reviews": 12, "reviews_per_month": 0.6, "calculated_host_listings_count": 1,
        "availability_365": 90, "neighbourhood_group": "Queens", "neighbourhood": "Flushing",
    },
]

BOROUGHS = ["Manhattan", "Brooklyn", "Queens", "Bronx", "Staten Island"]

st.set_page_config(
    page_title="Room Type Predictor · NYC Airbnb",
    page_icon="🏙️",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ============================================================
# SESSION STATE
# ============================================================
if "example_idx" not in st.session_state:
    st.session_state.example_idx = 0
if "result" not in st.session_state:
    st.session_state.result = None


@st.cache_data(ttl=30, show_spinner=False)
def check_api():
    try:
        return requests.get(HEALTH_ENDPOINT, timeout=5).ok
    except requests.RequestException:
        return False


# Default field values in session state so "Try an example" updates them
defaults = {
    "latitude": 40.7128,
    "longitude": -74.0060,
    "neighbourhood_group": "Manhattan",
    "neighbourhood": "Williamsburg",
    "price": 150,
    "minimum_nights": 3,
    "availability_365": 180,
    "number_of_reviews": 24,
    "reviews_per_month": 1.2,
    "calculated_host_listings_count": 1,
}
for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v


def load_example():
    data = EXAMPLES[st.session_state.example_idx % len(EXAMPLES)]
    st.session_state.example_idx += 1
    for k, v in data.items():
        st.session_state[k] = v


# ============================================================
# CUSTOM CSS (Matches style (1).css)
# ============================================================
st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;600;700&family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@400;500;600&display=swap');
:root {
  --bg-deep: #0B0F1A;
  --bg-panel: #131A2C;
  --bg-panel-raised: #1A2340;
  --bg-input: #0F1526;
  --amber: #FFB454;
  --amber-glow: rgba(255, 180, 84, 0.55);
  --teal: #4FD1C5;
  --teal-glow: rgba(79, 209, 197, 0.4);
  --rose: #FF6B6B;
  --text-primary: #EDEDF2;
  --text-muted: #8B92A8;
  --text-faint: #5A6079;
  --border: rgba(255, 255, 255, 0.08);
  --border-strong: rgba(255, 255, 255, 0.16);
}

/* Base App Background */
.stApp {
  background:
    radial-gradient(ellipse 80% 50% at 50% -10%, rgba(255, 180, 84, 0.08), transparent 60%),
    linear-gradient(180deg, #0B0F1A 0%, #0D1220 55%, #0B0F1A 100%);
  color: var(--text-primary);
  font-family: 'Inter', sans-serif;
}

.block-container {
  max-width: 1180px;
  padding-top: 3rem;
  padding-bottom: 3rem;
}

/* Typography */
.eyebrow {
  font-family: 'JetBrains Mono', monospace;
  font-size: 12px;
  letter-spacing: 0.14em;
  text-transform: uppercase;
  color: var(--teal);
  margin-bottom: 14px;
}
.headline {
  font-family: 'Space Grotesk', sans-serif;
  font-size: clamp(32px, 4.5vw, 50px);
  line-height: 1.08;
  font-weight: 600;
  color: var(--text-primary);
  margin: 0 0 16px 0;
}
.subhead {
  font-size: 16px;
  line-height: 1.6;
  color: var(--text-muted);
  max-width: 540px;
  margin-bottom: 36px;
}
.section-legend {
  font-family: 'JetBrains Mono', monospace;
  font-size: 11px;
  letter-spacing: 0.1em;
  text-transform: uppercase;
  color: var(--text-faint);
  margin: 18px 0 10px 0;
}
.panel-title {
  font-family: 'Space Grotesk', sans-serif;
  font-size: 19px;
  font-weight: 600;
  color: var(--text-primary);
  margin: 0;
}

/* Cards / Panels */
.st-key-form_panel, .st-key-result_panel {
  background: linear-gradient(180deg, #131A2C, #131A2C 60%, #1A2340);
  border: 1px solid var(--border) !important;
  border-radius: 14px !important;
  padding: 18px 20px !important;
}

/* Inputs */
div[data-testid="stNumberInput"] input,
div[data-testid="stTextInput"] input,
div[data-testid="stSelectbox"] > div > div {
  background-color: var(--bg-input) !important;
  border: 1px solid var(--border) !important;
  border-radius: 8px !important;
  color: var(--text-primary) !important;
  font-family: 'JetBrains Mono', monospace !important;
}
div[data-testid="stNumberInput"] input,
div[data-testid="stTextInput"] input { border: none !important; }
label[data-testid="stWidgetLabel"] p {
  font-size: 12.5px !important;
  color: var(--text-muted) !important;
  font-family: 'Inter', sans-serif !important;
}

/* Primary Predict Button */
.stButton button[kind="primary"] {
  width: 100%;
  background: linear-gradient(135deg, #FFB454, #E8974C) !important;
  color: #17130A !important;
  border: none !important;
  border-radius: 8px !important;
  padding: 0.7rem 1.2rem !important;
  font-family: 'Space Grotesk', sans-serif !important;
  font-size: 15px !important;
  font-weight: 600 !important;
  box-shadow: 0 8px 24px -8px rgba(255, 180, 84, 0.5) !important;
  margin-top: 12px;
}
.stButton button[kind="primary"]:hover {
  box-shadow: 0 10px 28px -6px rgba(255, 180, 84, 0.7) !important;
}

/* Secondary Ghost Button ("Try an example") */
.stButton button[kind="secondary"] {
  background: transparent !important;
  border: 1px solid var(--border-strong) !important;
  color: var(--text-muted) !important;
  border-radius: 999px !important;
  font-size: 12.5px !important;
  padding: 0.35rem 0.9rem !important;
}
.stButton button[kind="secondary"]:hover {
  border-color: var(--teal) !important;
  color: var(--teal) !important;
  background: rgba(79, 209, 197, 0.06) !important;
}

/* API Status Badge */
.api-status {
  display: inline-flex;
  align-items: center;
  gap: 7px;
  font-family: 'JetBrains Mono', monospace;
  font-size: 11px;
  color: var(--text-faint);
  letter-spacing: 0.03em;
  margin-top: 4px;
}
.status-dot {
  width: 7px;
  height: 7px;
  border-radius: 50%;
  display: inline-block;
}
.status-dot.online {
  background: var(--teal);
  box-shadow: 0 0 6px 1px var(--teal-glow);
}
.status-dot.offline {
  background: var(--rose);
  box-shadow: 0 0 6px 1px rgba(255, 107, 107, 0.5);
}

/* Result Visuals */
.predicted-eyebrow {
  font-family: 'JetBrains Mono', monospace;
  font-size: 11px;
  letter-spacing: 0.1em;
  text-transform: uppercase;
  color: var(--text-faint);
}
.predicted-name {
  font-family: 'Space Grotesk', sans-serif;
  font-size: 30px;
  font-weight: 600;
  color: var(--amber);
  margin: 4px 0 24px 0;
}
.buildings-row {
  display: flex;
  align-items: flex-end;
  justify-content: center;
  gap: 24px;
  height: 175px;
  padding-bottom: 10px;
  margin-bottom: 24px;
  border-bottom: 1px solid var(--border);
}
.building-col {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: flex-end;
}
.building {
  width: 58px;
  background: linear-gradient(180deg, #1C2440, #141A30);
  border: 1px solid var(--border-strong);
  border-radius: 4px 4px 0 0;
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  grid-auto-rows: 10px;
  gap: 4px;
  padding: 6px;
  align-content: start;
}
.building.top {
  box-shadow: 0 0 22px -4px var(--amber-glow);
}
.win {
  background: rgba(255, 255, 255, 0.06);
  border-radius: 1px;
}
.win.lit {
  background: var(--amber);
  box-shadow: 0 0 5px 0 var(--amber-glow);
}
.building-caption {
  font-family: 'JetBrains Mono', monospace;
  font-size: 10.5px;
  color: var(--text-faint);
  margin-top: 8px;
  white-space: nowrap;
}

/* Probability Bars */
.prob-row { margin-bottom: 14px; }
.prob-header {
  display: flex;
  justify-content: space-between;
  font-size: 13.5px;
  margin-bottom: 6px;
}
.prob-name { color: var(--text-muted); }
.prob-value { font-family: 'JetBrains Mono', monospace; color: var(--text-primary); }
.prob-row.top .prob-name, .prob-row.top .prob-value { color: var(--amber); }
.prob-track {
  height: 6px;
  border-radius: 999px;
  background: var(--bg-input);
  overflow: hidden;
}
.prob-fill {
  height: 100%;
  border-radius: 999px;
  background: linear-gradient(90deg, var(--teal), var(--amber));
}

/* Empty State */
.result-empty {
  display: flex;
  flex-direction: column;
  align-items: center;
  text-align: center;
  padding: 46px 12px 26px;
  color: var(--text-faint);
  font-size: 14px;
}
.empty-buildings {
  display: flex;
  align-items: flex-end;
  gap: 8px;
  height: 90px;
  margin-bottom: 18px;
}
.mini-b {
  width: 28px;
  background: var(--bg-panel-raised);
  border: 1px solid var(--border);
  border-radius: 3px 3px 0 0;
  opacity: 0.6;
}
.page-footer {
  margin-top: 48px;
  text-align: center;
  font-size: 12px;
  color: var(--text-faint);
}
</style>
""",
    unsafe_allow_html=True,
)

# ============================================================
# HERO HEADER
# ============================================================
st.markdown(
    """
<div class="eyebrow">NYC Airbnb <span style="color:#5A6079;">·</span> Room Type Predictor</div>
<h1 class="headline">What kind of stay<br>is this listing?</h1>
<p class="subhead">
  Enter a listing's details and the model will predict whether it's an entire home,
  a private room, or a shared room — the way the city lights up differently behind each kind of door.
</p>
""",
    unsafe_allow_html=True,
)

# ============================================================
# MAIN 2-COLUMN GRID
# ============================================================
left_col, right_col = st.columns([1.05, 0.95], gap="large")

# ---------------- FORM PANEL ----------------
with left_col:
    with st.container(key="form_panel"):
        h1, h2 = st.columns([2.2, 1])
        with h1:
            st.markdown('<h2 class="panel-title">Listing details</h2>', unsafe_allow_html=True)
        with h2:
            st.button("Try an example", on_click=load_example, width="stretch")

        st.markdown('<div class="section-legend">Location</div>', unsafe_allow_html=True)
        c1, c2 = st.columns(2)
        with c1:
            latitude = st.number_input("Latitude", min_value=-90.0, max_value=90.0, step=0.000001, format="%.6f", key="latitude")
            neighbourhood_group = st.selectbox("Borough", options=BOROUGHS, key="neighbourhood_group")
        with c2:
            longitude = st.number_input("Longitude", min_value=-180.0, max_value=180.0, step=0.000001, format="%.6f", key="longitude")
            neighbourhood = st.text_input("Neighbourhood", placeholder="e.g. Williamsburg", key="neighbourhood")

        st.markdown('<div class="section-legend">Pricing & stay</div>', unsafe_allow_html=True)
        c3, c4 = st.columns(2)
        with c3:
            price = st.number_input("Price per night (USD)", min_value=1, step=1, key="price")
        with c4:
            minimum_nights = st.number_input("Minimum nights", min_value=1, max_value=365, step=1, key="minimum_nights")

        availability_365 = st.slider("Days available per year", min_value=0, max_value=365, key="availability_365")

        st.markdown('<div class="section-legend">Reviews & host</div>', unsafe_allow_html=True)
        c5, c6 = st.columns(2)
        with c5:
            number_of_reviews = st.number_input("Total reviews", min_value=0, step=1, key="number_of_reviews")
        with c6:
            reviews_per_month = st.number_input("Reviews per month", min_value=0.0, step=0.01, format="%.2f", key="reviews_per_month")

        calculated_host_listings_count = st.number_input(
            "Listings by this host", min_value=0, step=1, key="calculated_host_listings_count"
        )

        predict_clicked = st.button("Predict room type", type="primary", width="stretch")

        if predict_clicked:
            if not neighbourhood.strip():
                st.error("Please enter a neighbourhood name.")
            else:
                payload = {
                    "latitude": float(latitude),
                    "longitude": float(longitude),
                    "price": float(price),
                    "minimum_nights": int(minimum_nights),
                    "number_of_reviews": int(number_of_reviews),
                    "reviews_per_month": float(reviews_per_month),
                    "calculated_host_listings_count": int(calculated_host_listings_count),
                    "availability_365": int(availability_365),
                    "neighbourhood_group": neighbourhood_group,
                    "neighbourhood": neighbourhood.strip(),
                }
                st.session_state.result = None
                with st.spinner("Predicting room type..."):
                    try:
                        res = requests.post(PREDICT_ENDPOINT, json=payload, timeout=90)
                        if res.ok:
                            st.session_state.result = res.json()
                            check_api.clear()
                        else:
                            st.error(f"Request failed ({res.status_code}): {res.text}")
                    except requests.exceptions.RequestException:
                        check_api.clear()
                        st.error("Can't reach the prediction API. Make sure the FastAPI server is running and reachable.")

# ---------------- RESULT PANEL ----------------
with right_col:
    with st.container(key="result_panel"):
        rh1, rh2 = st.columns([1.8, 1])
        with rh1:
            st.markdown('<h2 class="panel-title">Prediction</h2>', unsafe_allow_html=True)
        with rh2:
            online = check_api()
            dot_cls = "online" if online else "offline"
            status_txt = "API connected" if online else "API unreachable"
            st.markdown(
                f'<div style="text-align:right;"><span class="api-status"><span class="status-dot {dot_cls}"></span>{status_txt}</span></div>',
                unsafe_allow_html=True,
            )

        if st.session_state.result is None:
            st.markdown(
                """
                <div class="result-empty">
                  <div class="empty-buildings">
                    <div class="mini-b" style="height:44px;"></div>
                    <div class="mini-b" style="height:68px;"></div>
                    <div class="mini-b" style="height:90px;"></div>
                  </div>
                  <p>Fill in the listing details and predict to see the city light up.</p>
                </div>
                """,
                unsafe_allow_html=True,
            )
        else:
            result = st.session_state.result
            predicted = result.get("Predicted_room_type") or result.get("prediction", "—")
            probs = result.get("Probability") or result.get("probability")
            has_probs = isinstance(probs, list) and len(probs) == len(ROOM_CLASSES)
            paired = [
                {**cls, "prob": probs[i] if has_probs else 0.0}
                for i, cls in enumerate(ROOM_CLASSES)
            ]

            # Predicted label
            st.markdown(
                f"""
                <div style="margin-top:18px;">
                  <div class="predicted-eyebrow">Most likely</div>
                  <div class="predicted-name">{predicted}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

            if not has_probs:
                st.warning(
                    "The API didn't return all three probabilities. "
                    "Update the /predict route in main.py and redeploy."
                )
            else:
                # Keep the HTML free of indentation and blank lines,
                # otherwise Markdown shows it on screen as code.
                buildings_html = '<div class="buildings-row">'
                for cls in paired:
                    total_wins = cls["rows"] * cls["cols"]
                    lit_count = round(total_wins * cls["prob"])
                    wins_html = "".join(
                        f'<div class="win {"lit" if w < lit_count else ""}"></div>'
                        for w in range(total_wins)
                    )
                    top_cls = "top" if cls["key"] == predicted else ""
                    buildings_html += (
                        '<div class="building-col">'
                        f'<div class="building {top_cls}" style="height:{cls["height"]}px;">{wins_html}</div>'
                        f'<div class="building-caption">{cls["label"]}</div>'
                        "</div>"
                    )
                buildings_html += "</div>"
                st.markdown(buildings_html, unsafe_allow_html=True)

                # Sorted probability bars
                prob_html = ""
                for cls in sorted(paired, key=lambda x: x["prob"], reverse=True):
                    pct = round(cls["prob"] * 100)
                    top_cls = "top" if cls["key"] == predicted else ""
                    prob_html += (
                        f'<div class="prob-row {top_cls}">'
                        '<div class="prob-header">'
                        f'<span class="prob-name">{cls["label"]}</span>'
                        f'<span class="prob-value">{pct}%</span>'
                        "</div>"
                        f'<div class="prob-track"><div class="prob-fill" style="width:{pct}%;"></div></div>'
                        "</div>"
                    )
                st.markdown(prob_html, unsafe_allow_html=True)

# ============================================================
# FOOTER
# ============================================================
st.markdown(
    '<div class="page-footer">Model served via FastAPI & scikit-learn · trained on NYC Airbnb listing data</div>',
    unsafe_allow_html=True,
)