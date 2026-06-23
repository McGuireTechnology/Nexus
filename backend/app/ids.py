import secrets
import time

ULID_ALPHABET = "0123456789ABCDEFGHJKMNPQRSTVWXYZ"


def _encode_crockford_base32(value: int, length: int) -> str:
    chars = []

    for _ in range(length):
        chars.append(ULID_ALPHABET[value & 0b11111])
        value >>= 5

    return "".join(reversed(chars))


def generate_ulid() -> str:
    timestamp_ms = int(time.time() * 1000)
    randomness = secrets.randbits(80)
    value = (timestamp_ms << 80) | randomness

    return _encode_crockford_base32(value, 26)
