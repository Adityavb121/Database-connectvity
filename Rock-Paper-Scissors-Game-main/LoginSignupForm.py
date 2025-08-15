import sqlite3
from tkinter import *
from tkinter import messagebox
from PIL import ImageTk, Image
import os

USER = ""
UserGender = ""
turns = 5
DB_USERS = "Users.db"
DB_LEADERBOARD = "LeaderBoard.db"
LAST_USER_FILE = "last_user.txt"

# --- Create DBs if missing ---
def init_databases():
    conn = sqlite3.connect(DB_USERS)
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS USERS(
            firstname TEXT,
            lastname TEXT,
            username TEXT UNIQUE,
            password TEXT,
            gender TEXT
        )
    """)
    conn.commit()
    conn.close()

    conn = sqlite3.connect(DB_LEADERBOARD)
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS LEADERBOARD(
            firstname TEXT PRIMARY KEY,
            GamesWon INTEGER DEFAULT 0,
            GamesLost INTEGER DEFAULT 0,
            GamesTied INTEGER DEFAULT 0,
            GamesPlayed INTEGER DEFAULT 0,
            WinningRate REAL DEFAULT 0.0
        )
    """)
    conn.commit()
    conn.close()

# --- Save & Load last user ---
def save_last_user(username):
    with open(LAST_USER_FILE, "w") as f:
        f.write(username)

def load_last_user():
    if os.path.exists(LAST_USER_FILE):
        with open(LAST_USER_FILE, "r") as f:
            return f.read().strip()
    return None

# --- DB insert for signup ---
def insert_user(fname, lname, username, password, gender):
    conn = sqlite3.connect(DB_USERS)
    c = conn.cursor()
    try:
        c.execute("INSERT INTO USERS VALUES (?, ?, ?, ?, ?)", (fname, lname, username, password, gender))
        conn.commit()
    except sqlite3.IntegrityError:
        messagebox.showerror("Error", "Username already exists!")
        conn.close()
        return False
    conn.close()

    conn = sqlite3.connect(DB_LEADERBOARD)
    c = conn.cursor()
    c.execute("INSERT OR IGNORE INTO LEADERBOARD VALUES (?, 0, 0, 0, 0, 0.0)", (fname,))
    conn.commit()
    conn.close()
    return True

# --- Check login ---
def check_login(username, password):
    conn = sqlite3.connect(DB_USERS)
    c = conn.cursor()
    c.execute("SELECT * FROM USERS WHERE username=? AND password=?", (username, password))
    data = c.fetchone()
    conn.close()
    return data

# --- Tkinter UI ---
root = Tk()
root.title("Login / Signup")
root.geometry("400x400")
root.resizable(False, False)

def welcome_user():
    root.destroy()
    os.system(f'python RockPaperScissors.py "{USER}"')

def login_page():
    for widget in root.winfo_children():
        widget.destroy()
    Label(root, text="Login", font=("Arial", 18, "bold")).pack(pady=10)

    user_entry = Entry(root, width=30)
    pass_entry = Entry(root, width=30, show="*")

    Label(root, text="Username").pack()
    user_entry.pack()
    Label(root, text="Password").pack()
    pass_entry.pack()

    def do_login():
        global USER, UserGender
        data = check_login(user_entry.get(), pass_entry.get())
        if data:
            USER = data[2]
            UserGender = data[4]
            save_last_user(USER)
            welcome_user()
        else:
            messagebox.showerror("Error", "Invalid username or password")

    Button(root, text="Login", bg="green", fg="white", command=do_login).pack(pady=10)
    Button(root, text="Go to Signup", command=signup_page).pack()

def signup_page():
    for widget in root.winfo_children():
        widget.destroy()
    Label(root, text="Sign Up", font=("Arial", 18, "bold")).pack(pady=10)

    fname = Entry(root, width=30)
    lname = Entry(root, width=30)
    user_entry = Entry(root, width=30)
    pass_entry = Entry(root, width=30, show="*")
    gender_var = StringVar(value="Male")

    for label, entry in [("First Name", fname), ("Last Name", lname),
                         ("Username", user_entry), ("Password", pass_entry)]:
        Label(root, text=label).pack()
        entry.pack()

    Radiobutton(root, text="Male", variable=gender_var, value="Male").pack()
    Radiobutton(root, text="Female", variable=gender_var, value="Female").pack()

    def do_signup():
        if insert_user(fname.get(), lname.get(), user_entry.get(), pass_entry.get(), gender_var.get()):
            messagebox.showinfo("Success", "Account created!")
            login_page()

    Button(root, text="Sign Up", bg="blue", fg="white", command=do_signup).pack(pady=10)
    Button(root, text="Go to Login", command=login_page).pack()

# --- Init ---
init_databases()
last_user = load_last_user()
if last_user:
    USER = last_user
    welcome_user()
else:
    login_page()

root.mainloop()
