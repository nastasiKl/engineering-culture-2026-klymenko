#!/usr/bin/env python3
"""Exit successfully only when the service health endpoint returns HTTP 200."""

from __future__ import annotations

import argparse
import sys
import urllib.error
import urllib.request


def main() -> int:
    parser = argparse.ArgumentParser(description="Перевірити доступність HTTP-сервісу")
    parser.add_argument("base_url", help="базова адреса сервісу, наприклад http://127.0.0.1:8000")
    args = parser.parse_args()
    url = f"{args.base_url.rstrip('/')}/health"

    try:
        with urllib.request.urlopen(url, timeout=3) as response:
            if response.status == 200:
                return 0
            print(f"Health check повернув HTTP {response.status}: {url}", file=sys.stderr)
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        print(f"Health check не пройшов для {url}: {exc}", file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
