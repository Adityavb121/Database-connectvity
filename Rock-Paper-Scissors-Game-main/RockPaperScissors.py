# RockPaperScissors.py  -- robust, ready to run
import sys
import os
import random
import sqlite3
from pathlib import Path
import tkinter as tk
from tkinter import messagebox, PhotoImage
from PIL import Image, ImageTk

# ---------- Paths ----------
SCRIPT_DIR = Path(__file__).resolve().parent
ASSETS_DIR = SCRIPT_DIR / "RockPaperScissorsImages"

def find_asset(name: str) -> str:
    """
    Look for 'name' in SCRIPT_DIR and ASSETS_DIR.
    Also tries case-insensitive / different-extension matches by stem.
    Raises FileNotFoundError with helpful diagnostics if not found.
    """
    tries = []
    # direct tries
    for folder in (SCRIPT_DIR, ASSETS_DIR):
        p = folder / name
        tries.append(p)
        if p.exists():
            return str(p)

    # try case-insensitive or same-stem different-ext
    lower_name = name.lower()
    for folder in (SCRIPT_DIR, ASSETS_DIR):
        if folder.exists():
            for f in folder.iterdir():
                if not f.is_file():
                    continue
                if f.name.lower() == lower_name:
                    return str(f)
                if Path(name).stem.lower() == f.stem.lower():
                    return str(f)

    # diagnostics: list files in both folders (if they exist)
    def list_files(folder: Path):
        if not folder.exists():
            return f"(folder not found: {folder})"
        return "\n".join(sorted([p.name for p in folder.iterdir() if p.is_file()]))

    msg = (
        f"Asset '{name}' not found.\n\nTried paths:\n"
        + "\n".join(f" - {p}" for p in tries)
        + f"\n\nFiles in script folder ({SCRIPT_DIR}):\n{list_files(SCRIPT_DIR)}\n\n"
        + f"Files in assets folder ({ASSETS_DIR}):\n{list_files(ASSETS_DIR)}\n\n"
        + "Fixes:\n"
        + " - Put the missing file into the script folder, or\n"
        + " - Put it into the RockPaperScissorsImages folder, or\n"
        + " - Rename the file to match the expected name/extension."
    )
    raise FileNotFoundError(msg)

# ---------- Start GUI (hidden while loading assets) ----------
root = tk.Tk()
root.withdraw()   # hide while we load and detect problems

# print debug info to console (helpful)
print("CWD:", os.getcwd())
print("Script dir:", SCRIPT_DIR)
print("Assets dir:", ASSETS_DIR)

# ---------- Load images (will raise a descriptive error if missing) ----------
try:
    rHandPhoto = PhotoImage(file=find_asset('rHand.png'))
    pHandPhoto = PhotoImage(file=find_asset('pHand.png'))
    sHandPhoto = PhotoImage(file=find_asset('sHand.png'))

    rockImage = ImageTk.PhotoImage(Image.open(find_asset("Rockimg.jpg")))
    paperImage = ImageTk.PhotoImage(Image.open(find_asset("Paperimg.jpg")))
    scissorImage = ImageTk.PhotoImage(Image.open(find_asset("Scissorsimg.jpg")))

    winImage = ImageTk.PhotoImage(Image.open(find_asset("YouWin.jpg")))
    loseImage = ImageTk.PhotoImage(Image.open(find_asset("YouLose.jpg")))
    tieImage = ImageTk.PhotoImage(Image.open(find_asset("YouTie.jpg")))

    confetiImg = PhotoImage(file=find_asset("confeti.gif"))
except FileNotFoundError as e:
    # show a friendly popup + print full diagnostics, then exit
    print("ASSET ERROR:\n", e)
    messagebox.showerror("Missing asset(s)", str(e))
    root.destroy()
    sys.exit(1)
except Exception as e:
    print("Unexpected error loading assets:", e)
    messagebox.showerror("Error loading assets", str(e))
    root.destroy()
    sys.exit(1)

# ---------- Leaderboard DB (ensure table exists) ----------
DB_PATH = SCRIPT_DIR / "LeaderBoard.db"
conn = sqlite3.connect(str(DB_PATH))
c = conn.cursor()
c.execute("""
CREATE TABLE IF NOT EXISTS LEADERBOARD (
    name TEXT PRIMARY KEY,
    won INTEGER DEFAULT 0,
    lost INTEGER DEFAULT 0,
    tied INTEGER DEFAULT 0,
    played INTEGER DEFAULT 0,
    rate REAL DEFAULT 0.0
)
""")
conn.commit()
conn.close()

# ---------- Show main window ----------
root.title('Rock Paper Scissors Game')
root.resizable(width=False, height=False)

click = True
userWin = 0
compWin = 0
counter = 0
turns = 5

# ---------- UI building and game logic (same as your original, cleaned) ----------
rHandButton = None
pHandButton = None
sHandButton = None

def changeLight():
    boardb.configure(bg='white')
    board.configure(bg='white')
    light.configure(bg='black', fg='white')
    dark.configure(bg='black', fg='white')

def changeDark():
    boardb.configure(bg='black')
    board.configure(bg='black')
    light.configure(bg='white', fg='black')
    dark.configure(bg='white', fg='black')

def exitall():
    boardb.destroy()

def getLeaderboard():
    global boardb, board, light, dark
    boardb = tk.Toplevel(root)
    boardb.title("Leader Board :)")
    boardb.configure(bg='white')
    board = tk.Frame(boardb, bg='white', padx=10, pady=10)
    board.grid(row=0, column=0, columnspan=3)
    conn = sqlite3.connect(str(DB_PATH))
    c = conn.cursor()
    c.execute("SELECT * FROM LEADERBOARD")
    data = c.fetchall()
    rowno = 2
    Heading = tk.Label(board, text="Leaderboard", bg='#dd2c00', fg='white', width=45, pady=10, padx=10)
    Heading.config(font=("Times", 20, "bold"))
    Heading.grid(row=0, column=0, columnspan=6, padx=5, pady=5)

    headers = [
        ("Name", '#0069b3'), ("Games Won", '#a617ff'), ("Games Lost", '#e01717'),
        ("Games Tied", '#e77c00'), ("Games Played", '#30b000'), ("Winning Rate", '#ff1f60')
    ]
    for col, (text, bg_color) in enumerate(headers):
        tk.Label(board, text=text, width=15, bg=bg_color, fg='white', padx=5, pady=5).grid(row=1, column=col, padx=2, pady=2)

    for record in data:
        colors = ['#3d7eac', '#b846ff', '#e33f3f', '#e38d2a', '#62be40', '#ff5385']
        for col, value in enumerate(record):
            tk.Label(board, text=value, width=15, bg=colors[col], fg='white', padx=5, pady=5).grid(row=rowno, column=col, padx=2, pady=2)
        rowno += 1

    conn.close()
    light = tk.Button(boardb, text="Light Theme", pady=7, command=changeLight, bg='black', fg='white', width=30)
    light.grid(row=1, column=0, pady=(0, 20))
    dark = tk.Button(boardb, text="Dark Theme", pady=7, command=changeDark, bg='black', fg='white', width=30)
    dark.grid(row=1, column=1, pady=(0, 20))
    exit_btn = tk.Button(boardb, text="Exit", pady=7, command=exitall, bg='red', fg='white', width=30)
    exit_btn.grid(row=1, column=2, pady=(0, 20))

def play():
    global rHandButton, pHandButton, sHandButton, userWin, compWin, Scoreboard, rockLabel, paperLabel, scissorLabel, buttonHolder
    rockLabel = tk.Label(root, text='Rock', bg='#238f02', fg='white', width=35, padx=10, pady=10)
    paperLabel = tk.Label(root, text='Paper', bg='#de9a03', fg='white', width=35, padx=10, pady=10)
    scissorLabel = tk.Label(root, text='Scissors', bg='#c20c0c', fg='white', width=35, padx=10, pady=10)
    rockLabel.grid(row=0, column=0, padx=5, pady=7)
    paperLabel.grid(row=0, column=1, padx=5, pady=5)
    scissorLabel.grid(row=0, column=2, padx=5, pady=5)

    rHandButton = tk.Button(root, image=rHandPhoto, command=lambda: youPick('rock'))
    pHandButton = tk.Button(root, image=pHandPhoto, command=lambda: youPick('paper'))
    sHandButton = tk.Button(root, image=sHandPhoto, command=lambda: youPick('scissors'))
    rHandButton.grid(row=1, column=0)
    pHandButton.grid(row=1, column=1)
    sHandButton.grid(row=1, column=2)

    Scoreboard = tk.Label(root, text=f"SCORE \n\n    USER - {userWin}\t\tCOMPUTER - {compWin}", bg='blue', fg='white', padx=10, pady=20)
    Scoreboard.config(font=("Times", 15))
    Scoreboard.grid(row=2, column=0, columnspan=2, sticky=tk.W + tk.E, padx=10, pady=10)

    buttonHolder = tk.Frame(root)
    buttonHolder.grid(row=2, column=2)
    resetButton = tk.Button(buttonHolder, text='RESET', fg='white', command=reset_frame, bg='green', width=30, pady=10)
    resetButton.pack(pady=5)
    LeaderBoardBtn = tk.Button(buttonHolder, text='Leader Board', fg='white', command=getLeaderboard, bg='black', width=30, pady=10)
    LeaderBoardBtn.pack(pady=5)

def computerPick():
    return random.choice(['rock', 'paper', 'scissors'])

def youPick(yourChoice):
    global click, userWin, compWin, Scoreboard, counter, turns
    compPick = computerPick()
    global rockLabel, paperLabel, scissorLabel
    if click:
        counter += 1
        if yourChoice == 'rock':
            rHandButton.configure(image=rockImage)
            rockLabel.configure(text='Rock')
            if compPick == 'rock':
                pHandButton.configure(image=rockImage)
                sHandButton.configure(image=tieImage)
                paperLabel.configure(text='Rock')
                scissorLabel.configure(text='Tie')
            elif compPick == 'paper':
                pHandButton.configure(image=paperImage)
                sHandButton.configure(image=loseImage)
                paperLabel.configure(text='Paper')
                scissorLabel.configure(text='Lose')
                compWin += 1
            else:
                pHandButton.configure(image=scissorImage)
                sHandButton.configure(image=winImage)
                paperLabel.configure(text='Scissors')
                scissorLabel.configure(text='Win')
                userWin += 1
        elif yourChoice == 'paper':
            rHandButton.configure(image=paperImage)
            rockLabel.configure(text='Paper')
            if compPick == 'rock':
                pHandButton.configure(image=rockImage)
                sHandButton.configure(image=winImage)
                paperLabel.configure(text='Rock')
                scissorLabel.configure(text='Win')
                userWin += 1
            elif compPick == 'paper':
                pHandButton.configure(image=paperImage)
                sHandButton.configure(image=tieImage)
                paperLabel.configure(text='Paper')
                scissorLabel.configure(text='Tie')
            else:
                pHandButton.configure(image=scissorImage)
                sHandButton.configure(image=loseImage)
                paperLabel.configure(text='Scissors')
                scissorLabel.configure(text='Lose')
                compWin += 1
        else:
            rHandButton.configure(image=scissorImage)
            rockLabel.configure(text='Scissors')
            if compPick == 'rock':
                pHandButton.configure(image=rockImage)
                sHandButton.configure(image=loseImage)
                paperLabel.configure(text='Rock')
                scissorLabel.configure(text='Lose')
                compWin += 1
            elif compPick == 'paper':
                pHandButton.configure(image=paperImage)
                sHandButton.configure(image=winImage)
                paperLabel.configure(text='Paper')
                scissorLabel.configure(text='Win')
                userWin += 1
            else:
                pHandButton.configure(image=scissorImage)
                sHandButton.configure(image=tieImage)
                paperLabel.configure(text='Scissors')
                scissorLabel.configure(text='Tie')
        click = False
    else:
        rHandButton.configure(image=rHandPhoto)
        pHandButton.configure(image=pHandPhoto)
        sHandButton.configure(image=sHandPhoto)
        rockLabel.configure(text='Rock')
        paperLabel.configure(text='Paper')
        scissorLabel.configure(text='Scissors')
        click = True

    # update scoreboard label (find it in grid)
    # For simplicity, rebuild the scoreboard text label
    for widget in root.grid_slaves():
        # update the scoreboard widget if text contains "SCORE"
        try:
            if isinstance(widget, tk.Label) and "SCORE" in widget.cget("text"):
                widget.config(text=f"SCORE \n\n    USER - {userWin}\t\tCOMPUTER - {compWin}")
                break
        except Exception:
            pass

    if counter == turns:
        message = 'You Won!!' if userWin > compWin else 'You Lose!!' if userWin < compWin else 'You Tied!!'
        top = tk.Toplevel(root)
        top.geometry('300x300')
        confetiLabel = tk.Label(top, image=confetiImg)
        confetiLabel.image = confetiImg
        confetiLabel.grid(row=0, column=0)
        messageFrame = tk.Frame(top)
        messageFrame.grid(row=0, column=0)
        msg_label = tk.Label(messageFrame, text=message)
        msg_label.config(font=("Times", 30, 'bold'))
        msg_label.pack()
        exitButton = tk.Button(messageFrame, text="Exit", bg='red', fg='white', width=10, padx=5, pady=5, command=root.quit)
        exitButton.config(font=("Times", 12))
        exitButton.pack(pady=5, padx=5)
        rHandButton.configure(state="disabled")
        pHandButton.configure(state="disabled")
        sHandButton.configure(state="disabled")

def reset_frame():
    global click
    rHandButton.configure(image=rHandPhoto)
    pHandButton.configure(image=pHandPhoto)
    sHandButton.configure(image=sHandPhoto)
    # attempt to find labels set in play(); if not yet created, ignore
    try:
        rockLabel.configure(text='Rock')
        paperLabel.configure(text='Paper')
        scissorLabel.configure(text='Scissor')
    except Exception:
        pass
    click = True

# build UI and start
play()
root.deiconify()   # show the window now that everything loaded
root.mainloop()
