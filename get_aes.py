import requests

FCTF = 'eyJleHAiOjE3NzU4Nzc2MzksInJvdXRlIjoidGVhbS0xMC05LXdoYXRhYm9yaW5ndGhpbmctMTc3NTg3NTgzMCJ9.6iAB7aefAS-0Vj9Lf5O5GJBMMQmyVaLYv6bIlq4SlxI'
GATEWAY = "http://gateway.sanchoi.iahn.hanoi.vn:30038"

def solve():
    # 1. Login as member01
    r = requests.post(f"{GATEWAY}/login", 
                     json={'username':'member01','password':'hello2026'}, 
                     cookies={'FCTF_Auth_Token': FCTF})
    if r.status_code != 200:
        print(f"Login failed: {r.text}")
        return
    
    token = r.json().get('token')
    print(f"[*] JWT member01: {token}")

    # 2. Get AES token for member01 (Try POST)
    r2 = requests.post(f"{GATEWAY}/profile/apply", 
                     headers={'Authorization': f'Bearer {token}'}, 
                     cookies={'FCTF_Auth_Token': FCTF})
    
    aes_member = r2.headers.get("X-AES-Profile")
    print(f"[*] AES member01 (POST): {aes_member}")
    print(f"[*] Body: {r2.text}")
    print(f"[*] Status: {r2.status_code}")

    # 3. Get AES token for member01 (Try GET /profile/apply with profile header?)
    # or just check all headers
    print(f"[*] All Headers: {dict(r2.headers)}")

solve()
