import re


def object_key(value: str | None, fallback: str) -> str:
    source = (value or fallback or "KEY").strip()
    key = re.sub(r"[^A-Za-z0-9-]+", "", source)
    fallback_key = re.sub(r"[^A-Za-z0-9-]+", "", fallback or "KEY")
    return (key or fallback_key or "KEY")[:32]
