COMMON_SERVICES = {
    21: "FTP",
    22: "SSH",
    23: "TELNET",
    25: "SMTP",
    53: "DNS",
    80: "HTTP",
    443: "HTTPS"
}


def detect_service(port, banner):
    if port in COMMON_SERVICES:
        return COMMON_SERVICES[port]
    elif "HTTP" in banner:
        return "HTTP"
    return "Unknown"
