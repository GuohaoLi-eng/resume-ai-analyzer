import hashlib


def calculate_sha256(file_bytes: bytes) -> str:
    if not isinstance(file_bytes, bytes):
        raise TypeError("file_bytes must be bytes")

    return hashlib.sha256(file_bytes).hexdigest()
