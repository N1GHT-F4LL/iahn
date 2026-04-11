import requests

base = "http://gateway.sanchoi.iahn.hanoi.vn:30038"
cookies = {'FCTF_Auth_Token': 'eyJleHAiOjE3NzU4NzU2NzQsInJvdXRlIjoidGVhbS0xMC05LXdoYXRhYm9yaW5ndGhpbmctMTc3NTg3Mzg2NSJ9.Pq3lcj79e6E2sxnXgZfrLckrDBCsz-v4esZghPISzok'}
paths = ['/jwks.json', '/.well-known/jwks.json', '/public.pem', '/key.pub', '/key.key', '/keys.json', '/admin/key']

for p in paths:
    url = base + p
    r = requests.get(url, cookies=cookies)
    print(f"{url}: {r.status_code}")
    if r.status_code == 200:
        print(f"Content: {r.text[:200]}")
