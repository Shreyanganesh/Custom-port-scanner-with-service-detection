import argparse
import socket
import ssl
import time
import os
import requests
from concurrent.futures import ThreadPoolExecutor

from service_detection import detect_service
from performance import update_metrics, print_metrics
from utils import save_results

open_ports = []

SSL_PORTS = [443, 8443, 465, 993, 995]


def scan_port(target, port):
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(1)

        start = time.time()

        # SSL only for specific ports
        if port in SSL_PORTS:
            context = ssl.create_default_context()
            sock = context.wrap_socket(sock, server_hostname=target)

        result = sock.connect_ex((target, port))
        latency = (time.time() - start) * 1000

        update_metrics(latency)

        if result == 0:
            try:
                sock.send(b"HEAD / HTTP/1.1\r\n\r\n")
                banner = sock.recv(1024).decode(errors="ignore")
            except:
                banner = "Unknown"

            service = detect_service(port, banner)

            print(f"[OPEN] Port {port} | {service} | {latency:.2f} ms")
            open_ports.append((port, service, latency))

        sock.close()

        # Send telemetry to Dashboard (fire and forget)
        try:
            requests.post("http://127.0.0.1:5050/api/scan_event", json={
                "port": port,
                "status": "open" if result == 0 else "closed",
                "service": service if result == 0 else None,
                "latency": latency
            }, timeout=0.1)
        except:
            pass

    except:
        pass


def run_scan(target, ports, max_threads):
    with ThreadPoolExecutor(max_workers=max_threads) as executor:
        for port in ports:
            executor.submit(scan_port, target, port)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Advanced Port Scanner")
    parser.add_argument("target")
    parser.add_argument("start_port", type=int)
    parser.add_argument("end_port", type=int)
    parser.add_argument("--output")
    parser.add_argument("--top", action="store_true")
    parser.add_argument("--threads", type=int, default=100)
    parser.add_argument("--udp", action="store_true")

    args = parser.parse_args()

    try:
        target = socket.gethostbyname(args.target)
    except socket.gaierror:
        print("❌ Unable to resolve host")
        exit()

    print(f"\nScanning Target: {target}")
    print("-" * 50)
    
    try:
        requests.post("http://127.0.0.1:5050/api/configure", json={"server_ip": target}, timeout=0.5)
    except:
        pass

    start_time = time.time()

    # Thread control (congestion handling)
    max_threads = min(args.threads, os.cpu_count() * 50)

    if args.top:
        ports = [21, 22, 80, 443, 8080]
    else:
        ports = range(args.start_port, args.end_port + 1)

    run_scan(target, ports, max_threads)

    # UDP Scan
    if args.udp:
        from client2 import scan_udp
        print("\n[UDP SCAN STARTED]")
        for port in ports:
            scan_udp(target, port)

    print_metrics(start_time)

    if args.output:
        save_results(open_ports, args.output)