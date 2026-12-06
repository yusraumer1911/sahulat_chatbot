# Sahulat Chatbot

**FemHack 2026 | AI&DS Basic Batch 16 | Roll No. AI-898762**
**Track: Python Tool**

**Live app:** https://sahulatchatbot-kwrdujakw98svubwjtjvbh.streamlit.app

## 5-line plan
1. Karachi ke user ko service ki price aur apne area ka provider jaldi chahiye.
2. Chatbot English + Roman Urdu sawal keyword se samjhega.
3. Price aur provider ka jawab Sahulat Data Pack ki CSV files se aayega.
4. Refund / cancel / payment ke jawab sirf policies FAQ file se honge.
5. Booking request form validate karke CSV mein save hogi, phir view bhi hogi.

## Problem
Sahulat ek super app hai jahan ghar ki services, health, bills aur tutoring book hoti hai. User ko aksar ye nahi pata hota ke service kitne ki hai, mere area mein konsa provider available hai, aur refund ya cancel ki policy kya hai. Ye chatbot wahi teen sawal asaan Roman Urdu / English mein jawab deta hai.

## Features
- Price estimate: 17 services ki PKR range + average, final quote note ke saath
- Best provider search: service + area, verified pehle, rating ke hisaab se top 3, next available slot (6-12 Dec 2026)
- Policy FAQ: refund, cancel/reschedule (PKR 200 late fee home services), JazzCash / Easypaisa / Raast, female provider, support hours
- Booking request: naam, phone (03 se shuru, 11 digits), service, area, date validate karke `booking_requests.csv` mein save, aur saved requests view
- Error handling: khaali input, unknown sawal, galat phone, file na milna - program crash nahi hota
- Roman Urdu labels aur keywords (stretch goal) + summary report CSV export (stretch goal)
- Sidebar navigation with two pages: **Chatbot** and **Data Cleaning & Charts**
- Data Cleaning & Charts page: cleaning steps, data-quality table per file (rows, columns, missing cells, duplicates), metric cards, and 5 charts computed from the real CSV data - providers by area, average price by service, average rating by service, available slots by date, verified vs not verified - plus cleaned providers preview and CSV download
- Professional theme: deep teal + cream + orange gradient background, dark teal sidebar, white rounded cards, styled buttons and chat bubbles

## How to run

Streamlit version:
```bash
pip install -r requirements.txt
streamlit run app.py
```

Text menu version (bina Streamlit ke, demo backup):
```bash
python main.py
```
Menu: `1. Chat / Add booking request`, `2. View booking requests`, `3. Exit`

## Files
- `chatbot.py` - core logic: data load, keyword matching, price, provider search, FAQ, booking save/load
- `app.py` - Streamlit interface: sidebar navigation (Chatbot page with booking form + Data Cleaning & Charts page), professional theme
- `main.py` - text menu interface, wahi logic use karta hai
- `data/services.csv` - 17 services, PKR price ranges
- `data/providers.csv` - 180 providers, areas, ratings, verified
- `data/provider_availability.csv` - 3,166 slots, 6-12 Dec 2026
- `data/sahulat_policies_faq.md` - policy text, FAQ jawab isi se liye gaye hain
- `booking_requests.csv` - user ki booking requests yahan save hoti hain
- `summary_report.csv` - har service ke providers ki tadaad aur price range
- `requirements.txt` - sirf `streamlit`, yahi ek package use hua hai
- `flowchart.png` - project flowchart
- `TEST_CASES.md` - normal, invalid aur edge test cases
- `sahulat-chatbot-slides.pptx` - 5 presentation slides

## Dataset
Sahulat Data Pack (FemHack 2026, synthetic data - koi real log nahi hain).
Sirf clean files use hui hain: services, providers, provider availability, policies FAQ.

## AI tool declaration
Is project mein Muse AI assistant ki madad li gayi hai code likhne, debug karne aur documents tayyar karne mein, jaisa ke rules mein allowed hai. Student ne code review kiya, khud test kiya, aur har function explain kar sakti hai. Koi API key ya password use nahi hua.

## Known limitations
- Keyword matching hai, ML nahi - har tarah ka jumla nahi samjhega, unknown sawal pe examples de deta hai.
- Data synthetic hai aur slots sirf 6-12 Dec 2026 ke hain.
- Booking sirf request save hoti hai, real payment ya provider confirmation nahi hoti.
- Streamlit Cloud pe booking CSV har restart pe reset ho sakti hai, kyunke wahan file permanent nahi rehti.
