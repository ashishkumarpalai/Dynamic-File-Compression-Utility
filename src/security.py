
"""Optional AES-GCM envelope encryption helpers.
Keep keys outside source control; provide a 32-byte key as hex in an environment variable.
"""
import os
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

def encrypt_file(source, destination, key):
    if len(key) not in (16, 24, 32):
        raise ValueError("AES-GCM key must be 16, 24, or 32 bytes.")
    nonce = os.urandom(12)
    with open(source, "rb") as f:
        plaintext = f.read()
    ciphertext = AESGCM(key).encrypt(nonce, plaintext, b"DFC-ENC1")
    with open(destination, "wb") as f:
        f.write(b"DFC-ENC1" + nonce + ciphertext)
    return destination

def decrypt_file(source, destination, key):
    with open(source, "rb") as f:
        data = f.read()
    if not data.startswith(b"DFC-ENC1") or len(data) < 36:
        raise ValueError("Invalid encrypted DFC envelope.")
    plaintext = AESGCM(key).decrypt(data[8:20], data[20:], b"DFC-ENC1")
    with open(destination, "wb") as f:
        f.write(plaintext)
    return destination
