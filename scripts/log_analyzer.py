"""Prints a summary of an Apache or Nginx access log.

Usage: python3 log_analyzer.py access.log
"""
import re
import sys
from collections import Counter

# Example line:
# 203.0.113.7 - - [20/Dec/2026:10:00:01 +0000] "GET /home HTTP/1.1" 200 1024
# Groups:     (IP)            [time]     "method (page) protocol" (status)
LOG_LINE = re.compile(r'(\S+) .*?\[.*?\] "\S+ (\S+).*?" (\d{3}) ')


def analyze(lines):
    """Count the requests per IP address, page and status code."""
    ips = Counter()
    pages = Counter()
    statuses = Counter()

    for line in lines:
        match = LOG_LINE.match(line)
        if match:
            ip, page, status = match.groups()
            ips[ip] += 1
            pages[page] += 1
            statuses[status] += 1

    return ips, pages, statuses


def print_top(title, counter):
    print(f"\n{title}")
    for name, count in counter.most_common(10):
        print(f"{count:6}  {name}")


def main():
    if len(sys.argv) != 2:
        sys.exit("Usage: python3 log_analyzer.py <log file>")

    try:
        with open(sys.argv[1], encoding="utf-8", errors="replace") as log_file:
            ips, pages, statuses = analyze(log_file)
    except OSError as error:
        sys.exit(f"Cannot read the log file: {error}")

    print(f"Total requests: {statuses.total()}")
    print(f"404 errors: {statuses['404']}")
    print_top("Most requested pages", pages)
    print_top("IP addresses with the most requests", ips)
    print_top("Status codes", statuses)


if __name__ == "__main__":
    main()
