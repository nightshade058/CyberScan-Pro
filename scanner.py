import requests
import socket
from urllib.parse import urlparse

# ✅ Port Scanner Function
def scan_ports(host):
    print("\n🔍 Scanning Ports...")

    ports = [21, 22, 80, 443, 3306]

    for port in ports:
        s = socket.socket()
        s.settimeout(1)

        result = s.connect_ex((host, port))

        if result == 0:
            print(f"[OPEN] Port {port}")
        else:
            print(f"[CLOSED] Port {port}")

        s.close()


# ✅ SQL Injection Function
def test_sql_injection(url):
    print("\n🧪 Testing SQL Injection...")

    payload = "' OR '1'='1"

    if "?" in url:
        test_url = url + payload
    else:
        test_url = url + "?id=" + payload

    try:
        response = requests.get(test_url, timeout=5)
        content = response.text.lower()

        errors = ["sql syntax", "mysql", "syntax error", "database error"]

        for error in errors:
            if error in content:
                print("[!] Possible SQL Injection vulnerability detected!")
                return

        print("[+] No obvious SQL Injection vulnerability found")

    except Exception as e:
        print("SQL Test Error:", e)


# ✅ MAIN PROGRAM
url = input("Enter a website URL: ")

if not url.startswith("http"):
    url = "https://" + url

try:
    response = requests.get(url, timeout=5)

    print("\nScanning:", url)
    print("Status Code:", response.status_code)

    headers = response.headers

    if "X-Frame-Options" not in headers:
        print("[!] Missing X-Frame-Options → Clickjacking risk")

    if "Content-Security-Policy" not in headers:
        print("[!] Missing CSP → XSS risk")

    if "Strict-Transport-Security" not in headers:
        print("[!] Missing HSTS → HTTPS risk")

    # Extract host
    parsed_url = urlparse(url)
    host = parsed_url.netloc

    # Run scanners
    scan_ports(host)
    test_sql_injection(url)

    print("\nScan Complete ✅")

except requests.exceptions.Timeout:
    print("❌ Timeout")

except requests.exceptions.ConnectionError:
    print("❌ Connection error")

except Exception as e:
    print("Error:", e)