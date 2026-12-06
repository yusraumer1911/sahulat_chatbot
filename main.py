"""
Sahulat Chatbot - text menu version (main.py)

Run karne ke liye:  python main.py

Ye live demo ka backup hai. Agar Streamlit na chale,
to ye menu terminal mein wahi kaam karega.
Logic chatbot.py mein hai, ye file sirf menu dikhati hai.
"""

import chatbot


def add_booking(data):
    """User se booking ki maloomat lo aur CSV mein save karo."""
    print("\n--- Booking Request ---")
    name = input("Aapka naam: ")
    phone = input("Phone number (maslan 03001234567): ")

    print("Services:")
    service_names = [s["service_name"] for s in data["services"]]
    for number, service_name in enumerate(service_names, start=1):
        print(f"  {number}. {service_name}")

    choice = input("Service ka number likhein: ")
    try:
        index = int(choice) - 1
        service_name = service_names[index]
        if index < 0:
            raise IndexError
    except (ValueError, IndexError):
        print("Galat number hai. Booking cancel ho gayi.")
        return

    print("Areas:", ", ".join(chatbot.ALL_AREAS))
    area = input("Apna area likhein: ")
    # Area ka naam sahi spelling mein badlo agar mil jaye.
    found_area = chatbot.find_area(area)
    if found_area is not None:
        area = found_area

    booking_date = input("Date likhein (YYYY-MM-DD, maslan 2026-12-07): ")
    note = input("Note (optional, khaali bhi chhor sakte hain): ")

    ok, message = chatbot.save_booking(
        name, phone, service_name, area, booking_date, note)
    print(message)


def view_bookings():
    """Saved booking requests screen pe dikhao."""
    bookings = chatbot.load_bookings()
    if not bookings:
        print("\nAbhi koi booking request save nahi hai.")
        return
    print("\n--- Saved Booking Requests ---")
    for number, booking in enumerate(bookings, start=1):
        print(f"{number}. {booking['name']} | {booking['phone']} | "
              f"{booking['service']} | {booking['area']} | {booking['date']}")


def chat(data):
    """Chatbot se baat karo. 'exit' likhne se wapas menu pe jao."""
    print("\nChatbot se sawal poochein. Wapas jaane ke liye 'exit' likhein.")
    while True:
        user_text = input("\nAap: ")
        if user_text.strip().lower() == "exit":
            break
        print("\nSahulat:", chatbot.get_reply(user_text, data))


def main():
    """Main menu loop: 1. Chat/Add, 2. View, 3. Exit."""
    data = chatbot.load_data()
    if not data["services"]:
        print("Data load nahi ho saka. data/ folder check karein.")
        return

    print("=" * 40)
    print("  Sahulat Chatbot - Khush Aamdeed!")
    print("=" * 40)

    while True:
        print("\nMenu:")
        print("  1. Chat karein / Booking request add karein")
        print("  2. Booking requests dekhein")
        print("  3. Exit")
        choice = input("Apna choice likhein (1/2/3): ").strip()

        if choice == "1":
            print("\n  a. Chatbot se sawal poochein")
            print("  b. Booking request add karein")
            sub_choice = input("a ya b likhein: ").strip().lower()
            if sub_choice == "a":
                chat(data)
            elif sub_choice == "b":
                add_booking(data)
            else:
                print("Galat choice hai, sirf a ya b likhein.")
        elif choice == "2":
            view_bookings()
        elif choice == "3":
            print("Allah Hafiz! Shukriya.")
            break
        else:
            # Invalid input pe program crash nahi hoga.
            print("Galat choice hai. Sirf 1, 2 ya 3 likhein.")


if __name__ == "__main__":
    main()
