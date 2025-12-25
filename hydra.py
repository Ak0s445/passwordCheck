import hashlib
import csv
import tkinter as tk
import ttkbootstrap as tb
from ttkbootstrap.constants import *
from tkinter import filedialog, messagebox


# -------------------------------
# Hash autodetektáló
# -------------------------------
def detect_hash_type(hash_value: str):
    length = len(hash_value)
    if length == 32:
        return "MD5"
    elif length == 40:
        return "SHA1"
    elif length == 64:
        return "SHA256"
    else:
        return "Ismeretlen"


# -------------------------------
# Hash elkészítése a megfelelő típusban
# -------------------------------
def hash_string(word: str, hash_type: str):
    if hash_type == "MD5":
        return hashlib.md5(word.encode()).hexdigest()
    elif hash_type == "SHA1":
        return hashlib.sha1(word.encode()).hexdigest()
    elif hash_type == "SHA256":
        return hashlib.sha256(word.encode()).hexdigest()
    return None


# -------------------------------
# User fájl betöltése
# -------------------------------
def load_user_file():
    path = filedialog.askopenfilename(filetypes=[("CSV/TXT", "*.csv *.txt")])
    if not path:
        return

    users.clear()
    user_list.delete(0, END)

    with open(path, "r", encoding="utf-8") as f:
        reader = csv.reader(f)
        for row in reader:
            if len(row) >= 2:
                username, h = row[0].strip(), row[1].strip()
                users.append({"username": username, "hash": h})
                user_list.insert(END, username)

    messagebox.showinfo("Siker", "User file betöltve!")


# -------------------------------
# Wordlist betöltése
# -------------------------------
def load_wordlist():
    path = filedialog.askopenfilename(filetypes=[("Text", "*.txt")])
    if not path:
        return

    wordlist.clear()

    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            wordlist.append(line.strip())

    messagebox.showinfo("Siker", f"Wordlist betöltve! Szavak: {len(wordlist)}")


# -------------------------------
# Audit futtatása
# -------------------------------
def run_audit():
    result_table.delete(*result_table.get_children())

    if not users or not wordlist:
        messagebox.showerror("Hiba", "Tölts be user fájlt ÉS wordlistet!")
        return

    for u in users:
        uname = u["username"]
        h = u["hash"]
        hash_type = detect_hash_type(h)
        match = "Nincs"

        # Wordlist audit (NEM törés)
        for word in wordlist:
            generated = hash_string(word, hash_type)
            if generated == h:
                match = f"Gyenge jelszó: {word}"
                break

        result_table.insert("", END, values=(uname, hash_type, h, match))


# -------------------------------
# GUI indítása
# -------------------------------
app = tb.Window(title="Password Audit Tool", themename="darkly", size=(1000, 600))

users = []
wordlist = []

frm = tb.Frame(app, padding=20)
frm.pack(fill="both", expand=True)

# Bal oldal – felhasználók
tb.Label(frm, text="Felhasználók", font=("Segoe UI", 12, "bold")).grid(row=0, column=0, sticky="w")

user_list_frame = tb.Frame(frm)
user_list_frame.grid(row=1, column=0, padx=10, pady=5, sticky="ns")

user_list_scroll = tb.Scrollbar(user_list_frame, orient="vertical", bootstyle="info")
user_list_scroll.pack(side="right", fill="y")

user_list = tk.Listbox(
    user_list_frame,
    height=20,
    bg="#1e1e1e",
    fg="white",
    selectbackground="#007bff",
    highlightthickness=0,
    activestyle="none",
    yscrollcommand=user_list_scroll.set
)
user_list.pack(side="left", fill="y")

user_list_scroll.config(command=user_list.yview)

# Jobb oldal – Audit eredmények
tb.Label(frm, text="Audit eredmények", font=("Segoe UI", 12, "bold")).grid(row=0, column=1, sticky="w", padx=20)

cols = ("username", "hash type", "hash", "result")
result_table = tb.Treeview(frm, columns=cols, show="headings", height=18, bootstyle="primary")

for c in cols:
    result_table.heading(c, text=c.upper())
    result_table.column(c, width=220)

result_table.grid(row=1, column=1, padx=20, pady=5, sticky="nsew")

# Gombok
btnfrm = tb.Frame(app)
btnfrm.pack(pady=10)

tb.Button(btnfrm, text="User fájl betöltése", bootstyle="success-outline", command=load_user_file).grid(row=0, column=0, padx=10)
tb.Button(btnfrm, text="Wordlist betöltése", bootstyle="warning-outline", command=load_wordlist).grid(row=0, column=1, padx=10)
tb.Button(btnfrm, text="Audit indítása", bootstyle="primary", command=run_audit).grid(row=0, column=2, padx=10)

app.mainloop()
