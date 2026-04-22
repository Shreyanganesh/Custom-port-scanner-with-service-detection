import os
from cryptography.hazmat.primitives import serialization, hashes
from cryptography.hazmat.primitives.asymmetric import padding


def save_results(open_ports, filename):
    with open(filename, "w") as f:
        for port in open_ports:
            f.write(f"Port {port} OPEN\n")


def load_public_key():
    key_path = os.path.join(os.path.dirname(__file__), "keys", "public.pem")
    with open(key_path, "rb") as f:
        return serialization.load_pem_public_key(f.read())


def encrypt_message(message, public_key):
    return public_key.encrypt(
        message.encode(),
        padding.OAEP(
            mgf=padding.MGF1(algorithm=hashes.SHA256()),
            algorithm=hashes.SHA256(),
            label=None
        )
    )
