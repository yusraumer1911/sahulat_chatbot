# Test Cases - Sahulat Chatbot

Saare test asal mein chala ke check kiye gaye hain (6 Dec 2026).
Actual result wahi hai jo program ne diya.

| # | Type | Input | Expected | Actual | Pass? |
|---|---|---|---|---|---|
| 1 | Normal (price) | `AC repair ki price kitni hai?` | AC Repair ki PKR range aur average | `AC Repair ki price PKR 2,500 se PKR 6,000 tak hai. Average taqreeban PKR 4,250` + final quote note + PKR 200 late fee note | ✅ |
| 2 | Normal (provider + area) | `Clifton mein plumber chahiye` | Clifton ke top verified plumbers, rating aur next slot ke saath | Yasir Khan rating 4.53 Verified, next slot 2026-12-06 11:00; Rizwan Hussain 4.33; Sana Sheikh 3.81. Saath mein price PKR 700-2,800 | ✅ |
| 3 | Normal (Roman Urdu) | `bijli wala chahiye Gulshan mein` | Electrician samjhe, Gulshan-e-Iqbal ke providers de | Anum Hussain rating 4.83 Verified, next slot 2026-12-06 19:00. Price PKR 800-3,000 | ✅ |
| 4 | Normal (FAQ) | `Refund policy kya hai?` | FAQ file wali refund policy | 60 minute no-show pe full refund, adhoora kaam up to 50%, 7 din baad no refund, Raast/wallet 3-5 din | ✅ |
| 5 | Invalid (phone) | Booking form: naam `Test`, phone `12345` | Booking save na ho, saaf error aaye | `Phone number 11 digits ka hona chahiye aur 03 se shuru ho` - save nahi hui | ✅ |
| 6 | Invalid (khaali naam) | Booking form: naam khaali, phone `03001234567` | Booking save na ho, error aaye | `Naam likhna zaroori hai.` | ✅ |
| 7 | Edge (khaali input) | Chat mein kuch nahi likha | Crash na ho, example ke saath dobara poochhe | `Aap ne kuch likha nahi. Maslan likhein: 'Clifton mein plumber chahiye'` | ✅ |
| 8 | Edge (unknown sawal) | `xyzabc` | Polite fallback + 3 examples | `Maaf kijiye, ye sawal samajh nahi aaya...` + price/provider/refund examples | ✅ |
| 9 | Edge (sirf area, service nahi) | `Clifton` | Service poochhe, crash na ho | `Clifton ke liye konsi service chahiye? Maslan: 'Clifton mein electrician chahiye'` | ✅ |
| 10 | Normal (booking save/load) | Naam `Test User`, phone `03001234567`, Plumber, Clifton, 2026-12-07 | CSV mein save ho aur view mein nazar aaye | `Booking request save ho gayi hai.` View mein wahi row mili | ✅ |
| 11 | Invalid (menu choice) | Text menu mein `9` likha | Crash na ho, galat choice ka message aaye | `Galat choice hai. Sirf 1, 2 ya 3 likhein.` Menu dobara aaya | ✅ |

## Kaise test kiya
- `chatbot.get_reply()` ko upar wale sawalon se Python mein chala ke output parha.
- `save_booking()` / `load_bookings()` ko alag test CSV pe chala ke save + load verify kiya.
- `python main.py` text menu ko input de ke chalaya (chat, view, galat choice, exit).
- Streamlit app ko AppTest se chalaya, koi exception nahi aaya.
