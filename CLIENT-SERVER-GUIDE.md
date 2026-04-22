# 🖥️ Client-Server Port Scanner Setup

## System Overview

**This Machine (SERVER):** Runs `server.py` and listens on multiple ports
**Another Machine (CLIENT):** Runs `client1.py` to scan this machine

---

## Step 1: Get Your Machine's IP Address


### On SERVER (This Machine - Windows)

```powershell
ipconfig
```

Look for **IPv4 Address** (e.g., `192.168.1.100` or `10.0.0.50`)

---

## Step 2: Start the Server

On this machine, run:

```powershell
cd "C:\Users\DELL\Downloads\Custom port scanner with service detection\port-scanner"
py server.py --all --udp
```

**Output should look like:**

```
============================================================
 PORT SCANNER TEST SERVER
============================================================

Listening on ports: [21, 22, 25, 53, 80, 110, 143, 443, 3306, 5432, 8080, 9999]

[LISTENING] TCP port 21 (FTP)
[LISTENING] TCP port 22 (SSH)
[LISTENING] TCP port 80 (HTTP)
[LISTENING] TCP port 443 (HTTPS)
...
```

The server is now ready to accept connections.

---

## Step 3: Run the Scanner from Another Machine

On another machine, download the project or copy the `port-scanner` folder, then run:

```powershell
cd port-scanner
py client1.py 192.168.1.100 1 1000
```

Replace `192.168.1.100` with your actual server machine IP.

---

## Server Command Options

### Run on specific ports only:

```powershell
py server.py --ports 21,22,80,443,8080
```

### Listen on both TCP and UDP:

```powershell
py server.py --all --udp
```

### Listen on default common ports (no UDP):

```powershell
py server.py
```

---

## Expected Output

### On SERVER:

```
[LISTENING] TCP port 80 (HTTP)
[LISTENING] TCP port 443 (HTTPS)
[TCP] ('192.168.w.x', 54321) connected to port 80 (HTTP)
[TCP] ('192.168.w.x', 54322) connected to port 443 (HTTPS)
```

### On CLIENT:

```
[OPEN] Port 21 | FTP | 220 FTP Service Ready | 12.45 ms
[OPEN] Port 22 | SSH | 220 SSH Service Ready | 10.32 ms
[OPEN] Port 80 | HTTP | 220 HTTP Service Ready | 8.67 ms
[OPEN] Port 443 | HTTPS | 220 HTTPS Service Ready | 11.23 ms

--- PERFORMANCE METRICS ---
Total Scan Time: 45.23s
Ports Scanned: 1000
Average Latency: 10.50 ms
```

---

## Testing on Same Machine (Localhost)

If you want to test locally first:

**Terminal 1 (Server):**

```powershell
py server.py --all
```

**Terminal 2 (Scanner):**

```powershell
py client1.py 127.0.0.1 1 100
```

---

## Network Requirements

✅ Both machines must be on same network or reachable
✅ Firewall might block some ports (add exceptions if needed)
✅ Server must be started before running the scanner

---

## Save Results from CLIENT

After scanning, save output on the client:

```powershell
py client1.py 192.168.1.100 1 1000 --output results.txt
```

This creates `results.txt` with all open ports found.
