import requests
import time
import datetime

GATEWAY = "http://gateway.sanchoi.iahn.hanoi.vn:30038"
COOKIES = {
    'FCTF_Auth_Token': 'eyJleHAiOjE3NzU4NzU2NzQsInJvdXRlIjoidGVhbS0xMC05LXdoYXRhYm9yaW5ndGhpbmctMTc3NTg3Mzg2NSJ9.Pq3lcj79e6E2sxnXgZfrLckrDBCsz-v4esZghPISzok'
}

def get_server_time():
    try:
        r = requests.get(f"{GATEWAY}/", cookies=COOKIES, timeout=5)
        date_str = r.headers.get('Date')
        print(f"[*] Server Date: {date_str}")
        return date_str
    except Exception as e:
        print(f"[!] Error: {e}")
        return None

get_server_time()
