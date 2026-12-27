"""Checks whether an application is UP or DOWN using its HTTP status code.

Usage: python3 app_health_checker.py https://example.com
"""
import argparse
import ssl
import sys
import urllib.error
import urllib.request


def check(url, ca_cert=None):
    """Return (is_up, message) for the given URL."""
    try:
        context = ssl.create_default_context(cafile=ca_cert)
        with urllib.request.urlopen(url, timeout=5, context=context) as response:
            return True, f"HTTP status {response.status}"
    except urllib.error.HTTPError as error:
        # The server answered, but with an error status (4xx or 5xx)
        return False, f"HTTP status {error.code}"
    except OSError as error:
        # No answer: connection refused, timeout, unknown host, bad certificate
        return False, f"no response: {error}"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("url")
    parser.add_argument("--ca-cert", help="certificate file to trust")
    args = parser.parse_args()

    is_up, message = check(args.url, args.ca_cert)
    if is_up:
        print(f"UP: {args.url} ({message})")
    else:
        print(f"DOWN: {args.url} ({message})")
        sys.exit(1)


if __name__ == "__main__":
    main()
