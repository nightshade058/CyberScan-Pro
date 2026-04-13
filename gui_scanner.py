import tkinter as tk
from tkinter import scrolledtext, ttk
import requests, socket, json, os, bcrypt, threading, time
from urllib.parse import urlparse
from reportlab.platypus import SimpleDocTemplate, Paragraph
from reportlab.lib.styles import getSampleStyleSheet
import winsound  # Windows sound

# -------------------- USER DATABASE --------------------

def load_users():
    if not os.path.exists("users.json"):
        return {}
    try:
        with open("users.json", "r") as f:
            data = f.read().strip()
            if not data:
                return {}
            return json.loads(data)
    except:
        return {}

def save_users(users):
    with open("users.json", "w") as f:
        json.dump(users, f)

# -------------------- SOUND --------------------

def play_sound():
    try:
        winsound.PlaySound("scan.wav", winsound.SND_FILENAME)
    except:
        pass

# -------------------- TYPING EFFECT --------------------

def type_output(text):
    for char in text:
        output_box.insert(tk.END, char)
        output_box.see(tk.END)
        output_box.update()
        time.sleep(0.003)

# -------------------- SCANNER --------------------

def scan_ports(host):
    result = "\n[PORT SCAN]\n"
    for port in [21, 22, 80, 443, 3306]:
        s = socket.socket()
        s.settimeout(1)
        res = s.connect_ex((host, port))
        result += f"{'✔' if res==0 else '✖'} Port {port}\n"
        s.close()
    return result

def test_sql_injection(url):
    payload = "' OR '1'='1"
    test_url = url + ("&id=" if "?" in url else "?id=") + payload
    try:
        r = requests.get(test_url, timeout=5)
        if any(err in r.text.lower() for err in ["sql", "mysql", "error"]):
            return "\n[!] SQL Injection Found\n"
        return "\n[+] No SQL Injection\n"
    except:
        return "\n[!] SQL Test Failed\n"

# -------------------- MAIN SCAN --------------------

def start_scan():
    url = entry.get().strip()

    if not url:
        update_status("Enter URL")
        return

    if not url.startswith("http"):
        url = "https://" + url

    output_box.delete(1.0, tk.END)
    update_status("Scanning...")
    progress['value'] = 10

    threading.Thread(target=play_sound).start()

    try:
        r = requests.get(url, timeout=5)
        progress['value'] = 40

        result = f"[TARGET] {url}\n[STATUS] {r.status_code}\n\n"

        headers = r.headers
        if "X-Frame-Options" not in headers:
            result += "✖ Missing X-Frame\n"
        if "Content-Security-Policy" not in headers:
            result += "✖ Missing CSP\n"

        progress['value'] = 70

        host = urlparse(url).netloc
        result += scan_ports(host)
        result += test_sql_injection(url)

        progress['value'] = 100

        type_output(result)
        logs_box.insert(tk.END, f"Scanned: {url}\n")

        update_status("Scan Complete")

    except:
        type_output("Error scanning\n")
        update_status("Failed")

# -------------------- EXPORT --------------------

def export_pdf():
    content = output_box.get(1.0, tk.END)
    doc = SimpleDocTemplate("report.pdf")
    styles = getSampleStyleSheet()
    doc.build([Paragraph(line, styles["Normal"]) for line in content.split("\n")])
    update_status("PDF saved")

# -------------------- LOGIN SYSTEM --------------------

def signup():
    user = username_entry.get()
    pwd = password_entry.get()

    users = load_users()

    if user in users:
        login_status.config(text="User exists")
        return

    hashed = bcrypt.hashpw(pwd.encode(), bcrypt.gensalt()).decode()
    users[user] = hashed

    save_users(users)
    login_status.config(text="Account created")

def check_login():
    user = username_entry.get()
    pwd = password_entry.get()

    users = load_users()

    if user in users and bcrypt.checkpw(pwd.encode(), users[user].encode()):
        login_window.destroy()
        main_app()
    else:
        login_status.config(text="Invalid login")

# -------------------- UI --------------------

def update_status(msg):
    status_label.config(text=msg)
    window.update()

def main_app():
    global window, entry, output_box, status_label, progress, logs_box

    window = tk.Tk()
    window.title("CyberScan Pro 🔐")
    window.geometry("1000x650")
    window.configure(bg="black")

    # Sidebar
    sidebar = tk.Frame(window, bg="#050505", width=200)
    sidebar.pack(side="left", fill="y")

    tk.Label(sidebar, text="CyberScan", fg="#ff2e93", bg="#050505",
             font=("Orbitron", 16, "bold")).pack(pady=20)

    button_style = {
        "bg": "#111",
        "fg": "#ff2e93",
        "activebackground": "#ff2e93",
        "activeforeground": "black",
        "relief": "flat",
        "font": ("Orbitron", 10),
        "width": 15
    }

    tk.Button(sidebar, text="Scan", command=start_scan, **button_style).pack(pady=10)
    tk.Button(sidebar, text="Export PDF", command=export_pdf, **button_style).pack(pady=10)
    tk.Button(sidebar, text="Exit", command=window.quit,
              bg="#ff2e93", fg="black",
              font=("Orbitron", 10, "bold"),
              relief="flat", width=15).pack(pady=10)

    # Main
    main = tk.Frame(window, bg="black")
    main.pack(fill="both", expand=True)

    entry = tk.Entry(main,
                     font=("Orbitron", 12),
                     bg="#111",
                     fg="#ff2e93",
                     insertbackground="#ff2e93")
    entry.pack(pady=10, ipady=5)

    # Progress bar
    style = ttk.Style()
    style.theme_use('default')
    style.configure("neon.Horizontal.TProgressbar",
                    troughcolor="#111",
                    background="#ff2e93",
                    thickness=6)

    progress = ttk.Progressbar(main,
                               style="neon.Horizontal.TProgressbar",
                               length=400)
    progress.pack()

    # Output
    output_box = scrolledtext.ScrolledText(
        main,
        font=("Orbitron", 10),
        bg="black",
        fg="#ff2e93",
        insertbackground="#ff2e93"
    )
    output_box.pack(padx=10, pady=10, fill="both", expand=True)

    # Logs panel
    logs_box = scrolledtext.ScrolledText(
        main,
        height=5,
        font=("Orbitron", 8),
        bg="#050505",
        fg="#ff2e93"
    )
    logs_box.pack(fill="x")

    # Status bar
    status_label = tk.Label(window,
                            text="Ready",
                            bg="black",
                            fg="#ff2e93",
                            font=("Orbitron", 9),
                            anchor="w")
    status_label.pack(fill="x")

    window.mainloop()

# -------------------- LOGIN SCREEN --------------------

def login_screen():
    global login_window, username_entry, password_entry, login_status

    login_window = tk.Tk()
    login_window.title("Login")
    login_window.geometry("300x250")
    login_window.configure(bg="black")

    tk.Label(login_window,
             text="CyberScan Login",
             fg="#ff2e93",
             bg="black",
             font=("Orbitron", 14)).pack(pady=15)

    username_entry = tk.Entry(login_window)
    username_entry.pack(pady=5)

    password_entry = tk.Entry(login_window, show="*")
    password_entry.pack(pady=5)

    tk.Button(login_window, text="Login", command=check_login).pack(pady=5)
    tk.Button(login_window, text="Sign Up", command=signup).pack(pady=5)

    login_status = tk.Label(login_window, text="", fg="red", bg="black")
    login_status.pack()

    login_window.mainloop()

# -------------------- START --------------------

login_screen()