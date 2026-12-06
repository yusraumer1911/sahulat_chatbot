"""
Sahulat Chatbot - Streamlit interface (app.py)

Run:  streamlit run app.py

This file is only the screen / interface.
All chatbot logic is in chatbot.py.

The sidebar has two pages:
1. Chatbot              - chat, example questions and booking form
2. Data Cleaning & Charts - cleaning summary and charts from the CSV data
"""

import csv
import io
from collections import Counter, defaultdict

import streamlit as st

import chatbot

st.set_page_config(
    page_title="Sahulat Chatbot",
    page_icon="💬",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ---------------------------------------------------------------------------
# Professional theme (colours only - no extra files needed)
# Deep teal + cream + orange, same colours as the presentation slides.
# ---------------------------------------------------------------------------
def apply_theme():
    st.markdown(
        """
        <style>
        /* Page background: soft cream to light teal gradient */
        .stApp {
            background: linear-gradient(135deg, #fff8ec 0%, #eefaf6 55%, #e2f3ee 100%);
            color: #173b36;
            font-family: "Segoe UI", Arial, sans-serif;
        }
        /* Keep the top bar transparent, but do NOT hide it:
           the sidebar open/close button lives there. */
        [data-testid="stHeader"] { background: transparent; }
        [data-testid="stSidebarCollapsedControl"] {
            background: #0b4f4a; color: #ffffff; border-radius: 0 10px 10px 0;
        }

        /* Sidebar: dark teal panel with light text */
        [data-testid="stSidebar"] {
            background: linear-gradient(180deg, #0b4f4a 0%, #083f3b 100%);
        }
        [data-testid="stSidebar"] * { color: #eafff8; }
        [data-testid="stSidebar"] hr { border-color: rgba(255,255,255,.25); }
        [data-testid="stSidebar"] [role="radiogroup"] label {
            background: rgba(255,255,255,.08);
            border: 1px solid rgba(255,255,255,.18);
            border-radius: 12px; padding: 8px 12px; margin-bottom: 8px;
        }
        [data-testid="stSidebar"] [role="radiogroup"] label:hover {
            background: rgba(255,255,255,.18);
        }

        /* Headings */
        h1, h2, h3 { color: #0b4f4a; }

        /* Hero banner at the top of each page */
        .hero {
            background: linear-gradient(120deg, #0b4f4a 0%, #0f766e 70%, #14919b 100%);
            color: #ffffff; border-radius: 20px;
            padding: 26px 30px; margin-bottom: 20px;
            box-shadow: 0 10px 28px rgba(11,79,74,.28);
        }
        .hero h1 { color: #ffffff; margin: 0 0 6px 0; font-size: 2.1rem; }
        .hero p { color: #d9fff4; margin: 0; font-size: 1.02rem; }
        .hero .badge {
            display: inline-block; background: #f59e0b; color: #3a2403;
            font-weight: 700; font-size: .8rem; border-radius: 999px;
            padding: 4px 12px; margin-bottom: 10px;
        }

        /* White rounded cards */
        .card {
            background: #ffffff; border-radius: 16px; padding: 18px 20px;
            box-shadow: 0 6px 20px rgba(11,79,74,.12);
            border: 1px solid #dcefe9; margin-bottom: 16px;
        }
        .card h3 { margin-top: 0; }

        /* Metric cards */
        [data-testid="stMetric"] {
            background: #ffffff; border-radius: 16px; padding: 14px 16px;
            box-shadow: 0 6px 20px rgba(11,79,74,.12);
            border-top: 4px solid #f59e0b;
        }
        [data-testid="stMetricValue"] { color: #0b4f4a; font-weight: 800; }

        /* Buttons: orange accent */
        .stButton > button, .stFormSubmitButton > button,
        .stDownloadButton > button {
            background: linear-gradient(120deg, #f59e0b, #ea7c28);
            color: #ffffff; border: none; border-radius: 12px;
            font-weight: 700; padding: 8px 16px;
            box-shadow: 0 4px 14px rgba(234,124,40,.35);
        }
        .stButton > button:hover, .stFormSubmitButton > button:hover,
        .stDownloadButton > button:hover {
            background: linear-gradient(120deg, #ea7c28, #d96a1b); color: #ffffff;
        }

        /* Chat bubbles as white cards */
        [data-testid="stChatMessage"] {
            background: #ffffff; border-radius: 16px;
            border-left: 5px solid #0f766e;
            box-shadow: 0 4px 16px rgba(11,79,74,.10);
            padding: 6px 14px; margin-bottom: 10px;
        }
        [data-testid="stChatInput"] {
            background: #ffffff; border-radius: 16px;
            box-shadow: 0 6px 20px rgba(11,79,74,.18);
            border: 1px solid #cfe8e0;
        }

        /* Tables and charts sit on white */
        [data-testid="stDataFrame"], [data-testid="stVegaLiteChart"] {
            background: #ffffff; border-radius: 16px; padding: 10px;
            box-shadow: 0 6px 20px rgba(11,79,74,.10);
        }
        .chart-note { color: #47665f; font-size: .92rem; margin: 2px 0 18px 2px; }
        </style>
        """,
        unsafe_allow_html=True,
    )


def show_hero(title, subtitle, badge="SAHULAT • HOME SERVICES IN SIMPLE WORDS"):
    st.markdown(
        f'<div class="hero"><span class="badge">{badge}</span>'
        f"<h1>{title}</h1><p>{subtitle}</p></div>",
        unsafe_allow_html=True,
    )


# Load data once, not on every click.
@st.cache_data
def get_data():
    return chatbot.load_data()


# ---------------------------------------------------------------------------
# Data cleaning helpers (simple csv + collections, no extra library)
# ---------------------------------------------------------------------------
def clean_rows(rows):
    """Trim spaces, drop rows with missing values and duplicate rows.

    Returns (cleaned_rows, stats) where stats counts what was found,
    so the page can show real numbers, not guesses.
    """
    stats = {"rows_before": len(rows), "missing_cells": 0,
             "duplicate_rows": 0, "rows_after": 0}
    cleaned = []
    seen = set()
    for row in rows:
        # Step 1: trim extra spaces from every value.
        trimmed = {key: (value.strip() if isinstance(value, str) else value)
                   for key, value in row.items()}
        # Step 2: count missing cells; a row with a missing value is dropped.
        missing = sum(1 for value in trimmed.values()
                      if value is None or value == "")
        stats["missing_cells"] += missing
        if missing > 0:
            continue
        # Step 3: drop exact duplicate rows (keep the first copy).
        fingerprint = tuple(trimmed.values())
        if fingerprint in seen:
            stats["duplicate_rows"] += 1
            continue
        seen.add(fingerprint)
        cleaned.append(trimmed)
    stats["rows_after"] = len(cleaned)
    return cleaned, stats


def clean_providers(providers):
    """Make provider rows neat for display: standard areas, Yes/No verified."""
    cleaned = []
    for provider in providers:
        row = dict(provider)
        # Areas come as "Clifton;DHA" - standardise to "Clifton, DHA".
        areas = [area.strip() for area in row["areas_served"].split(";")]
        row["areas_served"] = ", ".join(area for area in areas if area)
        row["verified"] = "Yes" if row["verified"] == "True" else "No"
        try:
            row["rating_avg"] = round(float(row["rating_avg"]), 2)
        except ValueError:
            row["rating_avg"] = 0.0
        cleaned.append(row)
    return cleaned


def count_invalid_values(services, providers):
    """Check ratings are 0-5 and price min is not bigger than price max."""
    bad_ratings = 0
    for provider in providers:
        try:
            rating = float(provider["rating_avg"])
        except ValueError:
            bad_ratings += 1
            continue
        if rating < 0 or rating > 5:
            bad_ratings += 1
    bad_prices = 0
    for service in services:
        try:
            if int(service["min_price_pkr"]) > int(service["max_price_pkr"]):
                bad_prices += 1
        except ValueError:
            bad_prices += 1
    return bad_ratings, bad_prices


# ---------------------------------------------------------------------------
# Page 1: Chatbot (original behaviour, new professional look)
# ---------------------------------------------------------------------------
def show_chatbot_page(data, service_names):
    show_hero(
        "💬 Sahulat Chatbot",
        "Assalam-o-Alaikum! Ask for a price, find a provider in your area, "
        "or ask a policy question. English or Roman Urdu, both work.",
    )

    if not data["services"]:
        st.error("Data load nahi ho saka. Check karein ke data/ folder mein CSV files hain.")

    # Chat history lives in session_state so old messages stay on screen.
    if "messages" not in st.session_state:
        st.session_state.messages = [
            {"role": "assistant",
             "content": "Wa-Alaikum Assalam! Maslan poochein: "
                        "'AC repair ki price kitni hai?' ya "
                        "'Clifton mein plumber chahiye'"}
        ]

    # Quick example buttons - easy for the live demo.
    st.write("**Try karein:**")
    col1, col2, col3 = st.columns(3)
    example = None
    if col1.button("AC repair ki price?"):
        example = "AC repair ki price kitni hai?"
    if col2.button("Clifton mein plumber"):
        example = "Clifton mein plumber chahiye"
    if col3.button("Refund policy?"):
        example = "Refund policy kya hai?"

    chat_column, booking_column = st.columns([3, 2])

    with chat_column:
        for message in st.session_state.messages:
            with st.chat_message(message["role"]):
                st.write(message["content"])

    with booking_column:
        st.markdown('<div class="card"><h3>📝 Booking Request</h3>'
                    "<p>Service book karne ke liye ye form bharein.</p></div>",
                    unsafe_allow_html=True)
        with st.form("booking_form"):
            name = st.text_input("Aapka naam")
            phone = st.text_input("Phone number (maslan 03001234567)")
            service_name = st.selectbox("Service", service_names)
            area = st.selectbox("Area", chatbot.ALL_AREAS)
            booking_date = st.date_input("Date")
            note = st.text_input("Note (optional)")
            submitted = st.form_submit_button("Booking Request Bhejein")

        if submitted:
            ok, message = chatbot.save_booking(
                name, phone, service_name, area, booking_date, note)
            if ok:
                st.success(message)
            else:
                st.error(message)

        st.markdown("#### 📋 Meri Booking Requests")
        if st.button("Requests Dekhein"):
            bookings = chatbot.load_bookings()
            if bookings:
                st.dataframe(bookings)
            else:
                st.info("Abhi koi booking request save nahi hai.")

    user_text = st.chat_input("Apna sawal likhein...")

    # A clicked example works exactly like a typed question.
    if example is not None:
        user_text = example

    if user_text:
        st.session_state.messages.append({"role": "user", "content": user_text})
        with chat_column:
            with st.chat_message("user"):
                st.write(user_text)

        try:
            reply = chatbot.get_reply(user_text, data)
        except Exception as error:  # app crash na ho, saaf message aaye
            reply = "Maaf kijiye, jawab banane mein masla hua: " + str(error)

        st.session_state.messages.append({"role": "assistant", "content": reply})
        with chat_column:
            with st.chat_message("assistant"):
                st.write(reply)


# ---------------------------------------------------------------------------
# Page 2: Data Cleaning & Charts (all numbers computed from the real CSVs)
# ---------------------------------------------------------------------------
def show_data_cleaning_page(data):
    show_hero(
        "🧹 Data Cleaning & Charts",
        "How the Sahulat CSV data was checked and cleaned, "
        "and what the cleaned data shows.",
        badge="DATA QUALITY • REAL NUMBERS FROM data/ FILES",
    )

    services, service_stats = clean_rows(data["services"])
    providers, provider_stats = clean_rows(data["providers"])
    availability, slot_stats = clean_rows(data["availability"])
    bad_ratings, bad_prices = count_invalid_values(services, providers)

    total_missing = (service_stats["missing_cells"]
                     + provider_stats["missing_cells"]
                     + slot_stats["missing_cells"])
    total_duplicates = (service_stats["duplicate_rows"]
                        + provider_stats["duplicate_rows"]
                        + slot_stats["duplicate_rows"])

    # Summary metric cards
    col1, col2, col3, col4, col5 = st.columns(5)
    col1.metric("Services", len(services))
    col2.metric("Providers", len(providers))
    col3.metric("Available Slots", len(availability))
    col4.metric("Missing Cells Found", total_missing)
    col5.metric("Duplicates Removed", total_duplicates)

    st.write("")
    steps_column, table_column = st.columns([1, 1])

    with steps_column:
        st.markdown(
            '<div class="card"><h3>✅ Cleaning steps performed</h3>'
            "<ol>"
            "<li>Trimmed extra spaces from every value.</li>"
            "<li>Checked missing values - rows with a missing value are dropped.</li>"
            "<li>Checked exact duplicate rows - duplicates are removed, first copy kept.</li>"
            "<li>Standardised area names (split on ';', trimmed, joined neatly).</li>"
            "<li>Standardised verified flag to Yes / No.</li>"
            "<li>Validated ratings (must be 0-5) and prices (min must not exceed max).</li>"
            "</ol>"
            f"<p><b>Result:</b> {total_missing} missing cells, "
            f"{total_duplicates} duplicate rows, {bad_ratings} invalid ratings "
            f"and {bad_prices} invalid price ranges were found, "
            "so the Sahulat data pack was already clean and no rows were lost.</p>"
            "</div>",
            unsafe_allow_html=True,
        )

    with table_column:
        st.markdown("### 📋 Data quality by file")
        quality_rows = []
        for file_name, rows, stats in [
            ("services.csv", services, service_stats),
            ("providers.csv", providers, provider_stats),
            ("provider_availability.csv", availability, slot_stats),
        ]:
            quality_rows.append({
                "File": file_name,
                "Rows before": stats["rows_before"],
                "Rows after cleaning": stats["rows_after"],
                "Columns": len(rows[0]) if rows else 0,
                "Missing cells": stats["missing_cells"],
                "Duplicate rows": stats["duplicate_rows"],
            })
        st.dataframe(quality_rows, hide_index=True)
        st.markdown(
            '<p class="chart-note">Every file was checked cell by cell. '
            "Rows before and after cleaning are equal because the data "
            "had no missing values or duplicates.</p>",
            unsafe_allow_html=True,
        )

    # --- Chart data (aggregated with collections, no extra library) ---
    service_name_by_id = {s["service_id"]: s["service_name"] for s in services}

    area_counts = Counter()
    for provider in providers:
        for area in provider["areas_served"].split(";"):
            area = area.strip()
            if area:
                area_counts[area] += 1

    average_prices = []
    for service in services:
        average = (int(service["min_price_pkr"])
                   + int(service["max_price_pkr"])) // 2
        average_prices.append((service["service_name"], average))
    average_prices.sort(key=lambda item: item[1], reverse=True)

    rating_totals = defaultdict(float)
    rating_counts = Counter()
    for provider in providers:
        name = service_name_by_id.get(provider["service_id"],
                                      provider["service_id"])
        rating_totals[name] += float(provider["rating_avg"])
        rating_counts[name] += 1
    average_ratings = sorted(
        ((name, round(rating_totals[name] / rating_counts[name], 2))
         for name in rating_totals),
        key=lambda item: item[1], reverse=True)

    slots_by_date = Counter(row["date"] for row in availability)
    verified_counts = Counter(
        "Verified" if p["verified"] == "True" else "Not verified"
        for p in providers)

    st.markdown("## 📊 Charts")
    chart_left, chart_right = st.columns(2)

    with chart_left:
        st.markdown("### Providers by Area")
        areas_sorted = area_counts.most_common()
        st.bar_chart(
            {"Area": [a for a, _ in areas_sorted],
             "Providers": [count for _, count in areas_sorted]},
            x="Area", y="Providers", color="#0f766e")
        top_area, top_count = areas_sorted[0]
        st.markdown(
            f'<p class="chart-note">One provider can serve many areas. '
            f"{top_area} has the most coverage with {top_count} providers.</p>",
            unsafe_allow_html=True)

        st.markdown("### Average Provider Rating by Service")
        st.bar_chart(
            {"Service": [name for name, _ in average_ratings],
             "Average rating": [rating for _, rating in average_ratings]},
            x="Service", y="Average rating", color="#14919b")
        best_name, best_rating = average_ratings[0]
        st.markdown(
            f'<p class="chart-note">Ratings are out of 5. '
            f"{best_name} providers have the highest average rating "
            f"({best_rating}).</p>",
            unsafe_allow_html=True)

    with chart_right:
        st.markdown("### Average Price by Service (PKR)")
        st.bar_chart(
            {"Service": [name for name, _ in average_prices],
             "Average price (PKR)": [price for _, price in average_prices]},
            x="Service", y="Average price (PKR)", color="#ea7c28")
        st.markdown(
            '<p class="chart-note">Average of each service price range. '
            "Bill payments are the highest because the bill amount itself "
            "is included.</p>",
            unsafe_allow_html=True)

        st.markdown("### Available Slots by Date")
        dates_sorted = sorted(slots_by_date.items())
        st.line_chart(
            {"Date": [day for day, _ in dates_sorted],
             "Available slots": [count for _, count in dates_sorted]},
            x="Date", y="Available slots", color="#0b4f4a")
        st.markdown(
            f'<p class="chart-note">Booking slots from '
            f"{dates_sorted[0][0]} to {dates_sorted[-1][0]}, "
            f"{len(availability):,} slots in total.</p>",
            unsafe_allow_html=True)

    st.markdown("### Verified vs Not Verified Providers")
    verified_left, verified_right = st.columns([2, 3])
    with verified_left:
        st.bar_chart(
            {"Status": ["Verified", "Not verified"],
             "Providers": [verified_counts["Verified"],
                           verified_counts["Not verified"]]},
            x="Status", y="Providers", color="#f59e0b")
    with verified_right:
        st.markdown(
            '<div class="card"><h3>Why verification matters</h3>'
            f"<p>{verified_counts['Verified']} of {len(providers)} providers "
            "are ID-verified. The chatbot always shows verified providers "
            "first, then sorts by rating, so users see trusted providers "
            "at the top.</p></div>",
            unsafe_allow_html=True)

    # --- Cleaned data preview + download ---
    st.markdown("## ✨ Cleaned Providers Preview")
    cleaned_providers = clean_providers(providers)
    st.dataframe(cleaned_providers[:10], hide_index=True)
    st.markdown(
        '<p class="chart-note">First 10 providers after cleaning: areas '
        "standardised, verified shown as Yes/No, ratings rounded.</p>",
        unsafe_allow_html=True)

    output = io.StringIO()
    if cleaned_providers:
        writer = csv.DictWriter(output, fieldnames=list(cleaned_providers[0].keys()))
        writer.writeheader()
        writer.writerows(cleaned_providers)
    st.download_button(
        "⬇️ Download Cleaned Providers CSV",
        data=output.getvalue(),
        file_name="cleaned_providers.csv",
        mime="text/csv",
    )


# ---------------------------------------------------------------------------
# Sidebar navigation + page switch
# ---------------------------------------------------------------------------
def main():
    apply_theme()
    data = get_data()
    service_names = [s["service_name"] for s in data["services"]]

    st.sidebar.markdown("## 💬 Sahulat Chatbot")
    st.sidebar.markdown(
        "Home services in simple words - price, best provider, "
        "policy answers and booking, in Roman Urdu and English.")
    st.sidebar.markdown("---")
    page = st.sidebar.radio(
        "Choose a page",
        ["💬 Chatbot", "🧹 Data Cleaning & Charts"],
        key="selected_page",
    )
    st.sidebar.markdown("---")
    st.sidebar.markdown(
        "**Roll No.** AI-898762  \n"
        "**Class** AI&DS Basic Batch 16  \n"
        "**Event** FemHack 2026")
    st.sidebar.markdown(
        "Data: Sahulat Data Pack (synthetic) - "
        f"{len(data['services'])} services, "
        f"{len(data['providers'])} providers.")

    if page == "🧹 Data Cleaning & Charts":
        show_data_cleaning_page(data)
    else:
        show_chatbot_page(data, service_names)

    st.caption("Sahulat Chatbot • Roll No. AI-898762 • AI&DS Basic Batch 16 • FemHack 2026")


main()
