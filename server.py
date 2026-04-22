"""
server.py — Run this on the server laptop.

This script opens TCP listeners on common service ports and optionally UDP listeners.
It prints the server machine's LAN IP on startup so the client can scan it.

Usage examples:
    python server.py
    python server.py --all
    python server.py --ports 21,22,80,443
    python server.py --udp
"""

import argparse
import socket
import threading
import json
from http.server import HTTPServer, BaseHTTPRequestHandler

SERVER_STATE = {
    "tcp_ports": [],
    "udp_ports": [],
    "connections": []
}

class StatusHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/status':
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            self.wfile.write(json.dumps(SERVER_STATE).encode('utf-8'))
        else:
            self.send_response(404)
            self.end_headers()

def run_status_server():
    try:
        server = HTTPServer(('0.0.0.0', 5001), StatusHandler)
        print("[LISTEN] HTTP Server providing /status on port 5001")
        server.serve_forever()
    except Exception as e:
        print(f"[ERROR] Could not start status server: {e}")

COMMON_PORTS = {
    21:   "FTP",
    22:   "SSH",
    25:   "SMTP",
    53:   "DNS",
    80:   "HTTP",
    110:  "POP3",
    143:  "IMAP",
    443:  "HTTPS",
    3306: "MySQL",
    5432: "PostgreSQL",
    8080: "HTTP-Alt",
    9999: "Custom",
}


def get_local_ip():
    """Return the LAN IP address of this machine."""
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.connect(("8.8.8.8", 80))
        addr = sock.getsockname()[0]
        sock.close()
        return addr
    except Exception:
        return "unknown"


def handle_tcp_client(conn, addr, port, name):
    try:
        SERVER_STATE["connections"].append({
            "type": "TCP",
            "client_ip": addr[0],
            "client_port": addr[1],
            "target_port": port,
            "service": name
        })
        if len(SERVER_STATE["connections"]) > 100:
            SERVER_STATE["connections"].pop(0)

        banner = f"220 {name} Service Ready\r\n"
        conn.sendall(banner.encode())
        conn.recv(1024)
        print(f"[TCP] {addr[0]}:{addr[1]} -> port {port} ({name})")
    except Exception as exc:
        print(f"[TCP ERROR] port {port} ({name}): {exc}")
    finally:
        try:
            conn.close()
        except Exception:
            pass


def listen_tcp(port, service_name):
    try:
        SERVER_STATE["tcp_ports"].append({"port": port, "service": service_name})
        listener = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        listener.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        listener.bind(("0.0.0.0", port))
        listener.listen(5)
        print(f"[LISTEN] TCP  port {port:5d} ({service_name})")
        while True:
            conn, addr = listener.accept()
            threading.Thread(
                target=handle_tcp_client,
                args=(conn, addr, port, service_name),
                daemon=True,
            ).start()
    except KeyboardInterrupt:
        return
    except Exception as exc:
        print(f"[SKIP] TCP  port {port:5d} ({service_name}) - {exc}")


def listen_udp(port, service_name):
    try:
        SERVER_STATE["udp_ports"].append({"port": port, "service": service_name})
        listener = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        listener.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        listener.bind(("0.0.0.0", port))
        print(f"[LISTEN] UDP  port {port:5d} ({service_name})")
        while True:
            data, addr = listener.recvfrom(1024)
            print(f"[UDP] {addr[0]}:{addr[1]} -> port {port} ({service_name})")
            listener.sendto(b"ACK", addr)
    except KeyboardInterrupt:
        return
    except Exception as exc:
        print(f"[SKIP] UDP  port {port:5d} ({service_name}) - {exc}")


def parse_ports(value):
    ports = []
    for part in value.split(","):
        part = part.strip()
        if not part:
            continue
        try:
            ports.append(int(part))
        except ValueError:
            pass
    return ports


def main():
    parser = argparse.ArgumentParser(description="Server laptop for port scanner")
    parser.add_argument(
        "--ports",
        default=",".join(str(p) for p in COMMON_PORTS),
        help="Comma-separated ports to open",
    )
    parser.add_argument("--all", action="store_true", help="Open all common service ports")
    parser.add_argument("--udp", action="store_true", help="Also open UDP listeners")
    args = parser.parse_args()

    if args.all:
        ports = sorted(COMMON_PORTS)
    else:
        ports = parse_ports(args.ports)
        if not ports:
            ports = sorted(COMMON_PORTS)

    print("=" * 60)
    print("PORT SCANNER SERVER")
    print("=" * 60)
    print(f"LAN IP: {get_local_ip()}")
    print("Share this IP with the scanner laptop.")
    print("Listening on ports:")

    for port in ports:
        service_name = COMMON_PORTS.get(port, "Unknown")
        threading.Thread(target=listen_tcp, args=(port, service_name), daemon=True).start()

    if args.udp:
        for port in ports:
            service_name = COMMON_PORTS.get(port, "Unknown")
            threading.Thread(target=listen_udp, args=(port, service_name), daemon=True).start()

    # Start the status HTTP server
    threading.Thread(target=run_status_server, daemon=True).start()

    print("\nServer is running. Press Ctrl+C to stop.")

    try:
        threading.Event().wait()
    except KeyboardInterrupt:
        print("\nServer stopped.")


if __name__ == "__main__":
    main()
