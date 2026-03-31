import customtkinter as ctk
import requests
import threading
import json
import os

API_URL = "http://api.nbp.pl/api/exchangerates/tables/A/?format=json"
SETTINGS_FILE = "settings.json"

def load_settings():
    if os.path.exists(SETTINGS_FILE):
        with open(SETTINGS_FILE, "r", encoding="utf-8") as f:
            try:
                cfg = json.load(f)
                return cfg.get("darkmode", True)
            except:
                return True
    return True

def save_settings(value):
    with open(SETTINGS_FILE, "w", encoding="utf-8") as f:
        json.dump({"darkmode": value}, f)

def toggle_theme():
    ctk.set_appearance_mode("dark" if darkmode.get() else "light")
    save_settings(darkmode.get())

def start_thread():
    label.configure(text="Pobieranie...")
    threading.Thread(target=calculate).start()

def calculate():
    val_text = ValEntry.get().strip()
    code = CodeEntry.get().strip()
    try:
        amount_pln = float(val_text.replace(",", "."))
    except Exception:
        update_ui_text("Wpisano niepoprawne dane (kwota).")
        return

    try:
        rate, effective_date = fetch_rate(code)
    except Exception as e:
        update_ui_text(f"Błąd pobierania: {e}")
        return

    try:
        result = round(amount_pln / rate, 2)
        update_ui_text(f"To będzie: {result} {code}\nAktualne na: {effective_date}")
    except Exception as e:
        update_ui_text(f"Błąd przeliczenia: {e}")

def update_ui_text(text):
    label.configure(text=text)

def fetch_rate(code):
    try:
        resp = requests.get(API_URL, timeout=8)
        resp.raise_for_status()
        data = resp.json()
    except requests.RequestException as e:
        raise Exception("Brak połączenia lub błąd sieci.") from e
    except ValueError:
        raise Exception("Niepoprawna odpowiedź z serwera.")

    try:
        rates = data[0]["rates"]
        effective_date = data[0].get("effectiveDate", "brak daty")
    except (IndexError, KeyError):
        raise Exception("Nieoczekiwany format odpowiedzi API.")

    matches = [x.get("mid") for x in rates if x.get("code") == code]
    if not matches:
        raise Exception(f"Nie znaleziono kursu dla {code}.")
    return matches[0], effective_date

root = ctk.CTk()
root.title("KursWalut")
root.geometry("600x220")

darkmode_value = load_settings()
darkmode = ctk.BooleanVar(value=darkmode_value)
ctk.set_appearance_mode("dark" if darkmode_value else "light")

ctk.CTkCheckBox(root, text="Ciemny motyw", variable=darkmode, command=toggle_theme).pack(anchor='w', padx=10, pady=(10, 5))

ctk.CTkLabel(root, text="Kwota (PLN):").pack(anchor="w", padx=10)
ValEntry = ctk.CTkEntry(root)
ValEntry.pack(anchor="w", padx=10, pady=5)

ctk.CTkLabel(root, text="Waluta docelowa:").pack(anchor="w", padx=10)
CodeEntry = ctk.CTkOptionMenu(root, values=["EUR", "USD", "GBP"], dynamic_resizing=False)
CodeEntry.set("EUR")
CodeEntry.pack(anchor="w", padx=10, pady=5)

get_button = ctk.CTkButton(root, text="Pozyskaj Dane", command=start_thread)
get_button.pack(anchor="w", padx=10, pady=8)

label = ctk.CTkLabel(root, text="", wraplength=560, justify="left")
label.pack(anchor="w", padx=10, pady=5)

root.mainloop()
