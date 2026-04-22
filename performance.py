import time


total_ports = 0
latencies = []


def update_metrics(latency):
    global total_ports
    total_ports += 1
    latencies.append(latency)


def print_metrics(start_time):
    total_time = time.time() - start_time
    average_latency = sum(latencies) / len(latencies) if latencies else 0

    print("\n--- PERFORMANCE METRICS ---")
    print(f"Total Scan Time: {total_time:.2f}s")
    print(f"Ports Scanned: {total_ports}")
    print(f"Average Latency: {average_latency:.2f} ms")
