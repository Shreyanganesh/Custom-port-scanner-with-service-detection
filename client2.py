import argparse
import os
import socket
from cryptography.hazmat.primitives import serialization, hashes
from cryptography.hazmat.primitives.asymmetric import padding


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


def scan_udp(target, port):
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.settimeout(1)

    try:
        public_key = load_public_key()
        encrypted = encrypt_message("Ping", public_key)
    except Exception as e:
        print(f"ERROR loading public key: {e}")
        return

    try:
        sock.sendto(encrypted, (target, port))
        data, _ = sock.recvfrom(1024)
        print(f"[UDP OPEN] Port {port} | {len(data)} bytes received")
    except socket.timeout:
        print(f"[UDP NO RESPONSE] Port {port}")
    except Exception as e:
        print(f"[UDP ERROR] {e}")
    finally:
        sock.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="UDP RSA Port Scanner")
    parser.add_argument("target", help="Target hostname or IP")
    parser.add_argument("port", type=int, help="UDP port to scan")
    args = parser.parse_args()

    scan_udp(args.target, args.port)
