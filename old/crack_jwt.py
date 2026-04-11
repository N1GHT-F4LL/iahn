import base64
import json

# JWT Token bạn nhận được sau khi login
jwt_token = "eyJraWQiOiJrZXktcHJvZC12MSIsImFsZyI6IkhTMjU2IiwidHlwIjoiSldUIn0.eyJzdWIiOiJtZW1iZXIwMSIsInJvbGUiOiJ1c2VyIiwiaWF0IjoxNzc1ODczOTM2LCJleHAiOjE4MDc0MDk5MzZ9.YwMmOdXMgML1kqkkBfnrGimJNGt7n45Y6rWt93hlLl4"

def prepare_hashcat():
    print(f"[*] JWT Token: {jwt_token}")
    
    # Ghi token vào file để hashcat đọc
    with open("jwt_to_crack.txt", "w") as f:
        f.write(jwt_token)
    
    print("\n[+] ĐÃ TẠO FILE jwt_to_crack.txt")
    print("-" * 50)
    print("CÂU LỆNH HASHCAT TRÊN KALI (Dùng wordlist rockyou mặc định):")
    print("hashcat -m 16500 jwt_to_crack.txt /usr/share/wordlists/rockyou.txt")
    print("-" * 50)
    print("LƯU Ý: Nếu file rockyou.txt vẫn ở dạng nén, hãy chạy lệnh này trước:")
    print("sudo gunzip /usr/share/wordlists/rockyou.txt.gz")
    print("-" * 50)

if __name__ == "__main__":
    prepare_hashcat()
