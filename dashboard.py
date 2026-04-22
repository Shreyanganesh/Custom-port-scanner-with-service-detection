import os
import json
import logging
from flask import Flask, render_template, request, jsonify
import requests

app = Flask(__name__)
# Suppress werkzeug logging for cleaner output
log = logging.getLogger('werkzeug')
log.setLevel(logging.ERROR)

DASHBOARD_STATE = {
    "server_ip": "127.0.0.1",
    "scanned_ports": [],
}

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/configure', methods=['POST'])
def configure():
    data = request.json
    if "server_ip" in data:
        DASHBOARD_STATE["server_ip"] = data["server_ip"]
        # Clear previous scans when new target is set
        DASHBOARD_STATE["scanned_ports"] = []
    return jsonify({"status": "ok"})

@app.route('/api/scan_event', methods=['POST'])
def scan_event():
    event = request.json
    DASHBOARD_STATE["scanned_ports"].append(event)
    # Keep last 1000 scan events
    if len(DASHBOARD_STATE["scanned_ports"]) > 1000:
        DASHBOARD_STATE["scanned_ports"].pop(0)
    return jsonify({"status": "ok"})

@app.route('/api/state')
def get_state():
    server_ip = DASHBOARD_STATE["server_ip"]
    server_data = {"tcp_ports": [], "udp_ports": [], "connections": []}
    
    # Try fetching real-time data from the target server
    try:
        resp = requests.get(f"http://{server_ip}:5001/status", timeout=1)
        if resp.status_code == 200:
            server_data = resp.json()
    except Exception as e:
        server_data["error"] = "Server not reachable or status endpoint down."

    return jsonify({
        "server_ip": server_ip,
        "server_status": server_data,
        "client_scans": DASHBOARD_STATE["scanned_ports"]
    })

if __name__ == '__main__':
    print("="*60)
    print("🚀 DASHBOARD RUNNING AT: http://localhost:5050")
    print("="*60)
    app.run(host='0.0.0.0', port=5050, debug=False, threaded=True)
