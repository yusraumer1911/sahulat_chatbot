"""
Sahulat Chatbot - Streamlit interface (app.py)

Run karne ke liye:  streamlit run app.py

Ye file sirf screen / interface hai.
Saara dimagh (logic) chatbot.py mein hai.
"""

import streamlit as st

import chatbot

st.set_page_config(page_title="Sahulat Chatbot", page_icon="💬")

# Data ek dafa load karo, har click pe dobara nahi.
# @st.cache_data is liye lagaya hai.
@st.cache_data
def get_data():
    return chatbot.load_data()


data = get_data()
service_names = [s["service_name"] for s in data["services"]]

st.title("💬 Sahulat Chatbot")
st.write(
    "Assalam-o-Alaikum! Main Sahulat ka madadgar chatbot hoon. "
    "Price poochein, apne area mein provider dhundein, ya policy sawal karein. "
    "English ya Roman Urdu, dono chalegi."
)

if not data["services"]:
    st.error("Data load nahi ho saka. Check karein ke data/ folder mein CSV files hain.")

# ---------------- Sidebar: booking request ----------------
st.sidebar.header("📝 Booking Request")
st.sidebar.write("Service book karne ke liye ye form bharein.")

with st.sidebar.form("booking_form"):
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
        st.sidebar.success(message)
    else:
        st.sidebar.error(message)

st.sidebar.header("📋 Meri Booking Requests")
if st.sidebar.button("Requests Dekhein"):
    bookings = chatbot.load_bookings()
    if bookings:
        st.sidebar.dataframe(bookings)
    else:
        st.sidebar.info("Abhi koi booking request save nahi hai.")

# ---------------- Chat ----------------
# Chat history session_state mein rakhi hai, taake page refresh
# ke baghair purani baat-cheet nazar aati rahe.
if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "assistant",
         "content": "Wa-Alaikum Assalam! Maslan poochein: "
                    "'AC repair ki price kitni hai?' ya "
                    "'Clifton mein plumber chahiye'"}
    ]

# Quick example buttons - demo ke liye asaan.
st.write("**Try karein:**")
col1, col2, col3 = st.columns(3)
example = None
if col1.button("AC repair ki price?"):
    example = "AC repair ki price kitni hai?"
if col2.button("Clifton mein plumber"):
    example = "Clifton mein plumber chahiye"
if col3.button("Refund policy?"):
    example = "Refund policy kya hai?"

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.write(message["content"])

user_text = st.chat_input("Apna sawal likhein...")

# Button wala example bhi waisa hi hai jaisa type kiya hua sawal.
if example is not None:
    user_text = example

if user_text:
    st.session_state.messages.append({"role": "user", "content": user_text})
    with st.chat_message("user"):
        st.write(user_text)

    try:
        reply = chatbot.get_reply(user_text, data)
    except Exception as error:  # app crash na ho, saaf message aaye
        reply = "Maaf kijiye, jawab banane mein masla hua: " + str(error)

    st.session_state.messages.append({"role": "assistant", "content": reply})
    with st.chat_message("assistant"):
        st.write(reply)
