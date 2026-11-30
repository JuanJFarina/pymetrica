from hashlib import sha256


def stable_hash(kind: str, name: str) -> str:
    return sha256(f"{kind}:{name}".encode()).hexdigest()
