"""
Sahulat Chatbot - core logic (chatbot.py)

Ye file sirf logic hai: data load karna, sawal samajhna, jawab banana,
aur booking request CSV mein save/load karna.
Interface (Streamlit app.py aur text menu main.py) isi file ko use karte hain.

Sirf Python ki standard library use hui hai: csv, os, datetime.
Koi API key ya ML model nahi hai - keyword matching hai, jo explain karna asaan hai.
"""

import csv
import os
from datetime import date

# Data files is file ke saath wale "data" folder mein hain.
# Relative path use kiya hai taake GitHub / Streamlit pe bhi chale.
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
BOOKING_FILE = os.path.join(BASE_DIR, "booking_requests.csv")

BOOKING_FIELDS = ["name", "phone", "service", "area", "date", "note"]

# Har service ke keywords: English + Roman Urdu dono.
# Left side service_id hai jo services.csv mein hai.
SERVICE_KEYWORDS = {
    "S001": ["ac repair", "ac", "air conditioner", "thanda nahi"],
    "S002": ["electrician", "bijli wala", "bijli ka kaam", "wiring", "fan lagana", "light ka kaam"],
    "S003": ["plumber", "nalka", "pipe", "leak", "paani ka kaam", "bathroom leak"],
    "S004": ["deep cleaning", "safai", "cleaning", "ghar saaf"],
    "S005": ["carpenter", "badhai", "lakri", "furniture repair", "darwaza"],
    "S006": ["pest control", "pest", "keere", "cockroach", "deemak", "spray"],
    "S007": ["gp consultation", "doctor", "gp", "tabiyat", "bukhar"],
    "S008": ["lab test", "blood test", "test karwana", "lab"],
    "S009": ["physiotherapy", "physio", "exercise therapy"],
    "S010": ["dental", "daant", "dentist", "tooth"],
    "S011": ["electricity bill", "bijli ka bill", "bijli bill", "kelectric"],
    "S012": ["mobile top-up", "mobile topup", "top-up", "topup", "load karwana", "recharge"],
    "S013": ["internet bill", "internet", "wifi bill", "ptcl"],
    "S014": ["gas bill", "sui gas", "gas ka bill"],
    "S015": ["math tutor", "maths tutor", "math", "maths", "riyazi"],
    "S016": ["quran tutor", "quran", "tajweed"],
    "S017": ["coding class", "coding", "programming class", "python class"],
}

# Karachi areas. Lambi naam pehle rakhe hain taake "North Nazimabad"
# galti se sirf "Nazimabad" na ban jaye.
AREA_KEYWORDS = [
    ("north nazimabad", "North Nazimabad"),
    ("gulshan-e-iqbal", "Gulshan-e-Iqbal"),
    ("gulshan", "Gulshan-e-Iqbal"),
    ("gulistan-e-johar", "Gulistan-e-Johar"),
    ("johar", "Gulistan-e-Johar"),
    ("fb area", "FB Area"),
    ("federal b", "FB Area"),
    ("clifton", "Clifton"),
    ("dha", "DHA"),
    ("nazimabad", "Nazimabad"),
    ("pechs", "PECHS"),
    ("saddar", "Saddar"),
    ("malir", "Malir"),
    ("korangi", "Korangi"),
    ("lyari", "Lyari"),
]

ALL_AREAS = [
    "Clifton", "DHA", "Gulshan-e-Iqbal", "Nazimabad", "North Nazimabad",
    "PECHS", "Saddar", "Malir", "Korangi", "Lyari", "FB Area",
    "Gulistan-e-Johar",
]

PRICE_WORDS = ["price", "cost", "kitna", "kitne", "charges", "charge",
               "rate", "fees", "fee", "paisay", "paise", "qeemat"]
PROVIDER_WORDS = ["provider", "best", "available", "chahiye", "dhundo",
                  "find", "near", "book karna", "booking"]


def load_csv(filename):
    """Ek CSV file ko list of dicts mein load karo. File na mile to khaali list."""
    path = os.path.join(DATA_DIR, filename)
    try:
        with open(path, newline="", encoding="utf-8") as file:
            return list(csv.DictReader(file))
    except FileNotFoundError:
        print("File nahi mili:", path)
        return []
    except OSError as error:
        print("File parhne mein masla:", error)
        return []


def load_data():
    """Teeno data files load karke ek dict mein wapas karo."""
    return {
        "services": load_csv("services.csv"),
        "providers": load_csv("providers.csv"),
        "availability": load_csv("provider_availability.csv"),
    }


def find_service(text, services):
    """User ke text mein service keyword dhundo. Service dict ya None wapas karo."""
    text = text.lower()
    # Lambi keyword pehle check karo, maslan "bijli ka bill" pehle,
    # warna "bijli wala" se confuse ho sakta hai.
    all_keywords = []
    for service_id, keywords in SERVICE_KEYWORDS.items():
        for keyword in keywords:
            all_keywords.append((len(keyword), keyword, service_id))
    all_keywords.sort(reverse=True)

    for _length, keyword, service_id in all_keywords:
        # Chhote keywords (ac, gp) ke liye pura word check karo,
        # warna "ac" har word ke andar mil jayega.
        if len(keyword) <= 3:
            if keyword in text.split():
                break
            continue
        if keyword in text:
            break
    else:
        return None

    for service in services:
        if service["service_id"] == service_id:
            return service
    return None


def find_area(text):
    """User ke text mein Karachi ka area dhundo. Area naam ya None."""
    text = text.lower()
    for keyword, area_name in AREA_KEYWORDS:
        if keyword in text:
            return area_name
    return None


def price_answer(service):
    """Service ki price range aur average batao."""
    try:
        min_price = int(service["min_price_pkr"])
        max_price = int(service["max_price_pkr"])
    except (ValueError, KeyError):
        return "Is service ki price data mein theek nahi hai, support se pooch lein."

    average = (min_price + max_price) // 2
    answer = (
        f"{service['service_name']} ki price PKR {min_price:,} se "
        f"PKR {max_price:,} tak hai. Average taqreeban PKR {average:,} banta hai.\n"
        "Provider kaam shuru karne se pehle final quote confirm karega, "
        "us se zyada charge karna allowed nahi hai."
    )
    # Late cancellation fee sirf home services pe hai (FAQ policy).
    if service["category"] == "Home Services":
        answer += "\nNote: slot se 2 ghante se kam pehle cancel karne pe PKR 200 late fee hai."
    return answer


def next_slot(provider_id, availability):
    """Provider ka sab se pehla available slot dhundo."""
    slots = []
    for row in availability:
        if row["provider_id"] == provider_id:
            slots.append((row["date"], row["slot"]))
    if not slots:
        return "slot data mein nahi hai"
    slots.sort()
    return slots[0][0] + " " + slots[0][1]


def find_providers(service, area, providers, availability, limit=3):
    """Service (+ area) ke best providers do: verified pehle, phir rating."""
    matches = []
    for provider in providers:
        if provider["service_id"] != service["service_id"]:
            continue
        if area is not None:
            areas = [a.strip() for a in provider["areas_served"].split(";")]
            if area not in areas:
                continue
        matches.append(provider)

    def sort_key(provider):
        # Verified (True) pehle, phir zyada rating pehle.
        verified = 1 if provider["verified"] == "True" else 0
        try:
            rating = float(provider["rating_avg"])
        except ValueError:
            rating = 0
        return (verified, rating)

    matches.sort(key=sort_key, reverse=True)
    return matches[:limit]


def provider_answer(service, area, data):
    """Best providers ki list jawab ki surat mein banao."""
    providers = find_providers(
        service, area, data["providers"], data["availability"])

    if not providers:
        if area:
            return (f"Maaf kijiye, {area} mein {service['service_name']} ka "
                    "koi provider data mein nahi mila. Koi aur area try karein, "
                    "maslan Clifton ya Gulshan-e-Iqbal.")
        return f"Maaf kijiye, {service['service_name']} ka koi provider nahi mila."

    if area:
        lines = [f"{area} mein {service['service_name']} ke best providers:"]
    else:
        lines = [f"{service['service_name']} ke best providers "
                 "(area bata dein to aur behtar list dunga):"]

    for provider in providers:
        verified_text = "Verified" if provider["verified"] == "True" else "Not verified"
        slot = next_slot(provider["provider_id"], data["availability"])
        lines.append(
            f"- {provider['provider_name']} | Rating {provider['rating_avg']} | "
            f"{provider['years_experience']} saal experience | {verified_text} | "
            f"Next slot: {slot}"
        )

    lines.append(price_answer(service))
    lines.append("Booking ke liye sidebar / menu se booking request bhar dein.")
    return "\n".join(lines)


def faq_answer(text):
    """Policy sawalon ke jawab. Sirf sahulat_policies_faq.md ki maloomat."""
    text = text.lower()

    if any(word in text for word in ["refund", "paisa wapas", "paisay wapas", "wapsi"]):
        return ("Refund policy:\n"
                "- Provider slot ke 60 minute ke andar na aaye to full refund.\n"
                "- Kaam adhoora reh jaye to support review ke baad up to 50% refund, 48 ghanton mein.\n"
                "- Complete aur rated booking 7 din ke baad refundable nahi hai.\n"
                "- Refund original payment method pe wapas jata hai: Raast/wallet 3-5 working days, card 7 days.")

    if any(word in text for word in ["cancel", "reschedule", "time change", "slot change"]):
        return ("Cancel / reschedule policy:\n"
                "- Slot se 2 ghante pehle tak free cancel ya reschedule hai.\n"
                "- Uske baad home services pe PKR 200 late cancellation fee hai.\n"
                "- Health aur education services pe late fee nahi hai.")

    if any(word in text for word in ["jazzcash", "easypaisa", "raast", "payment", "pay kaise", "card se"]):
        return ("Payment ke tareeqay: Raast, JazzCash, Easypaisa, debit/credit card, "
                "Sahulat Wallet, aur cash on service.\n"
                "Agar paisay kat jayein lekin payment fail ho jaye to 24 ghanton mein "
                "auto-reverse ho jata hai, warna support escalate karta hai.")

    if any(word in text for word in ["female", "ladki provider", "aurat", "khawateen"]):
        return ("Ji, home visits ke liye female provider request ki ja sakti hai, "
                "jahan available ho. Verified providers ID check pass kar chuke hote hain.")

    if any(word in text for word in ["support", "rabta", "help centre", "insaan se", "human"]):
        return ("AI assistant 24/7 available hai. Human support subah 9 se raat 9 baje tak hai. "
                "Urgent safety masla ho to foran escalate kiya jata hai.")

    if any(word in text for word in ["quote", "zyada charge", "final price", "final quote"]):
        return ("App price range dikhati hai. Provider kaam shuru karne se pehle "
                "final quote confirm karta hai, aur confirmed quote se zyada "
                "charge karna allowed nahi hai. Aisa ho to report karein.")

    return None


def help_answer(services):
    """Chatbot kya kar sakta hai, examples ke saath."""
    names = ", ".join(service["service_name"] for service in services)
    return ("Main Sahulat chatbot hoon. Main ye kar sakta hoon:\n"
            "1. Price batana - maslan: 'AC repair ki price kitni hai?'\n"
            "2. Provider dhundna - maslan: 'Clifton mein plumber chahiye'\n"
            "3. Policy jawab - maslan: 'Refund policy kya hai?' ya 'Cancel kaise karun?'\n"
            "4. Booking request lena - sidebar / menu se form bhar dein.\n"
            f"Services: {names}")


def get_reply(user_text, data):
    """User ke sawal ka jawab banao. Ye chatbot ka main function hai."""
    # Edge case: khaali input
    if user_text is None or user_text.strip() == "":
        return "Aap ne kuch likha nahi. Maslan likhein: 'Clifton mein plumber chahiye'"

    text = user_text.lower().strip()
    services = data["services"]

    # Data hi load na hua ho to crash ki bajaye saaf message do.
    if not services:
        return ("Maaf kijiye, services ka data load nahi ho saka. "
                "Check karein ke data/services.csv file mojood hai.")

    # 1. Salaam / greeting
    if text in ["hi", "hello", "hlo", "salam", "assalam-o-alaikum",
                "assalamualaikum", "hey"]:
        return ("Wa-Alaikum Assalam! Main Sahulat chatbot hoon.\n"
                "Price poochein, provider dhundein, ya policy sawal karein.\n"
                "Maslan: 'AC repair ki price kitni hai?'")

    # 2. Help
    if any(word in text for word in ["help", "madad", "kya kar sakte", "kya kar sakta"]):
        return help_answer(services)

    # 3. Policy / FAQ sawal (refund, cancel, payment waghera)
    faq = faq_answer(text)
    if faq is not None:
        return faq

    # 4. Service aur area pehchano
    service = find_service(text, services)
    area = find_area(text)

    if service is not None:
        wants_price = any(word in text for word in PRICE_WORDS)
        wants_provider = any(word in text for word in PROVIDER_WORDS)
        # Sirf price poocha hai aur area nahi diya -> sirf price jawab.
        if wants_price and not wants_provider and area is None:
            return price_answer(service)
        # Warna provider list do (us mein price bhi shamil hai).
        return provider_answer(service, area, data)

    # 5. Area diya lekin service nahi
    if area is not None:
        return (f"{area} ke liye konsi service chahiye? Maslan likhein: "
                f"'{area} mein electrician chahiye'")

    # 6. Booking ka tareeqa poocha
    if "book" in text or "booking" in text:
        return ("Booking ke liye pehle service aur area batayein, maslan "
                "'Gulshan mein safai chahiye'. Phir sidebar / menu se "
                "booking request form bhar dein - naam, phone, service, area aur date.")

    # 7. Samajh nahi aaya - polite fallback examples ke saath
    return ("Maaf kijiye, ye sawal samajh nahi aaya. Main Sahulat services, "
            "price, provider aur policy mein madad kar sakta hoon.\n"
            "Try karein:\n"
            "- 'AC repair ki price kitni hai?'\n"
            "- 'Clifton mein plumber chahiye'\n"
            "- 'Refund policy kya hai?'")


def validate_booking(name, phone, service_name, area, booking_date):
    """Booking form check karo. (theek_hai, error_message) wapas karo."""
    if name is None or name.strip() == "":
        return False, "Naam likhna zaroori hai."
    phone = (phone or "").strip().replace(" ", "").replace("-", "")
    if len(phone) != 11 or not phone.isdigit() or not phone.startswith("03"):
        return False, "Phone number 11 digits ka hona chahiye aur 03 se shuru ho, maslan 03001234567."
    if not service_name:
        return False, "Service select karein."
    if not area:
        return False, "Area select karein."
    if booking_date is None:
        return False, "Date select karein."
    return True, ""


def save_booking(name, phone, service_name, area, booking_date, note="",
                 filename=None):
    """Booking request CSV mein save karo. Pehle validate karta hai."""
    ok, error = validate_booking(name, phone, service_name, area, booking_date)
    if not ok:
        return False, error

    if filename is None:
        filename = BOOKING_FILE

    # Date ko text bana lo (Streamlit date object bhi de sakta hai).
    if isinstance(booking_date, date):
        booking_date = booking_date.isoformat()

    file_exists = os.path.exists(filename)
    try:
        with open(filename, "a", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=BOOKING_FIELDS)
            if not file_exists:
                writer.writeheader()
            writer.writerow({
                "name": name.strip(),
                "phone": phone.strip(),
                "service": service_name,
                "area": area,
                "date": booking_date,
                "note": (note or "").strip(),
            })
    except OSError as error:
        return False, "Booking save nahi ho saki: " + str(error)

    return True, "Booking request save ho gayi hai. Shukriya!"


def load_bookings(filename=None):
    """Saved booking requests CSV se load karo."""
    if filename is None:
        filename = BOOKING_FILE
    try:
        with open(filename, newline="", encoding="utf-8") as file:
            return list(csv.DictReader(file))
    except FileNotFoundError:
        return []
    except OSError:
        return []


def export_summary(data, filename=None):
    """Summary report CSV banao: har service, providers ki tadaad, price range."""
    if filename is None:
        filename = os.path.join(BASE_DIR, "summary_report.csv")

    rows = []
    for service in data["services"]:
        count = 0
        for provider in data["providers"]:
            if provider["service_id"] == service["service_id"]:
                count += 1
        rows.append({
            "service_id": service["service_id"],
            "category": service["category"],
            "service_name": service["service_name"],
            "min_price_pkr": service["min_price_pkr"],
            "max_price_pkr": service["max_price_pkr"],
            "providers_count": count,
        })

    try:
        with open(filename, "w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=list(rows[0].keys()))
            writer.writeheader()
            writer.writerows(rows)
    except (OSError, IndexError) as error:
        return False, "Summary export nahi ho saka: " + str(error)

    return True, f"Summary report save ho gaya: {filename} ({len(rows)} services)"
