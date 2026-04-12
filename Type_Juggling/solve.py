import hashlib


MAGIC_INPUTS = [
    "QNKCDZO",
    "240610708",
    "s155964671a",
    "0e215962017",
]


def is_magic_md5(value: str) -> bool:
    digest = hashlib.md5(value.encode()).hexdigest()
    return digest.startswith("0e") and digest[2:].isdigit()


def main() -> None:
    print("Known MD5 magic hashes:\n")
    for candidate in MAGIC_INPUTS:
        digest = hashlib.md5(candidate.encode()).hexdigest()
        status = "magic" if is_magic_md5(candidate) else "normal"
        print(f"{candidate:>12} -> {digest} [{status}]")

    print("\nUse one of the values above in the vulnerable form field, typically named 'hash'.")


if __name__ == "__main__":
    main()
